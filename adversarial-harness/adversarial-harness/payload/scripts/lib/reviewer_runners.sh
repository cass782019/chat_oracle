#!/usr/bin/env bash
# Funções para invocar cada reviewer. Cada uma SEMPRE produz um JSON válido
# em $out_file (mesmo em caso de erro/ausência de CLI), no schema padrão
# acrescido de reviewers_ran:[{reviewer,status,reason}].
#
# Exceções tratadas: CLI ausente, auth ausente, erro de API transitório
# (retry+backoff), erro de auth, quota esgotada (cooldown 6h), contexto
# estourado, timeout, JSON malformado.

# --- Tunables ---
MAX_RETRIES="${ADV_MAX_RETRIES:-2}"
BACKOFF_BASE="${ADV_BACKOFF_BASE:-2}"        # segundos: tentativa n espera n*BASE+ (2,4)
COOLDOWN_SECS="${ADV_COOLDOWN_SECS:-21600}"  # 6h
COOLDOWN_DIR="${ADV_COOLDOWN_DIR:-$HOME/.claude/logs/adversarial}"

# --- JSON helpers (sem jq na escrita: printf seguro) ---

# _emit_status <out_file> <reviewer> <status> <reason> [findings_json]
# findings_json default "[]". reason é escapado.
_emit_status() {
  local out_file="$1" reviewer="$2" status="$3" reason="$4" findings="${5:-[]}"
  local esc_reason
  esc_reason=$(printf '%s' "$reason" | sed 's/\\/\\\\/g; s/"/\\"/g' | tr -d '\n\r')
  printf '{"reviewer":"%s","findings":%s,"reviewers_ran":[{"reviewer":"%s","status":"%s","reason":"%s"}]}' \
    "$reviewer" "$findings" "$reviewer" "$status" "$esc_reason" > "$out_file"
}

# baseline: no-op vazio
_ensure_empty() {
  _emit_status "$2" "$1" "skipped_no_cli" "CLI nao instalado"
}

# --- Cooldown (circuit-breaker pra quota esgotada) ---

_cooldown_file() { echo "$COOLDOWN_DIR/.cooldown_$1"; }

_cooldown_active() {
  local f; f=$(_cooldown_file "$1")
  [[ -f "$f" ]] || return 1
  local ts now
  ts=$(cat "$f" 2>/dev/null || echo 0)
  now=$(date +%s)
  if (( now - ts < COOLDOWN_SECS )); then
    return 0
  fi
  rm -f "$f" 2>/dev/null || true   # expirou
  return 1
}

_set_cooldown() {
  mkdir -p "$COOLDOWN_DIR" 2>/dev/null || true
  date +%s > "$(_cooldown_file "$1")" 2>/dev/null || true
}

# --- Classificação de erro a partir do stderr ---
# Ecoa: transient | auth | quota | context | unknown
_classify_error() {
  local err_file="$1"
  [[ -f "$err_file" ]] || { echo "unknown"; return; }
  local txt
  txt=$(tr 'A-Z' 'a-z' < "$err_file" 2>/dev/null)
  case "$txt" in
    *"insufficient_quota"*|*"quota exceeded"*|*"usage limit"*|*"billing"*|*"out of credit"*|*"credit balance"*|*"402"*|*"payment required"*|*"no credits"*)
      echo "quota" ;;
    *"context length"*|*"context_length"*|*"too many tokens"*|*"maximum context"*|*"prompt is too long"*)
      echo "context" ;;
    *"401"*|*"403"*|*"unauthorized"*|*"invalid api key"*|*"authentication"*|*"permission denied"*|*"set an auth"*|*"auth method"*|*"not logged in"*|*"please login"*|*"please log in"*)
      echo "auth" ;;
    *"429"*|*"rate limit"*|*"rate_limit"*|*"500"*|*"502"*|*"503"*|*"504"*|*"timeout"*|*"timed out"*|*"econnreset"*|*"socket hang up"*|*"network"*|*"enotfound"*|*"eai_again"*)
      echo "transient" ;;
    *)
      echo "unknown" ;;
  esac
}

# --- Runner genérico com retry/backoff ---
# _run_with_retry <reviewer> <out_file> <invoke_fn>
# invoke_fn: função que recebe (raw_file, err_file), roda o CLI, retorna exit code.
# Em sucesso DEVE deixar o JSON do schema em <raw_file> via stdout capturado.
# Define globais: _RWR_STATUS, _RWR_REASON, _RWR_FINDINGS
_run_with_retry() {
  local reviewer="$1" out_file="$2" invoke_fn="$3"
  local raw="$out_file.raw" err="$out_file.err"
  local attempt=0 rc cls

  while :; do
    : > "$raw"; : > "$err"
    "$invoke_fn" "$raw" "$err"
    rc=$?

    if [[ "$rc" -eq 0 ]]; then
      # tenta extrair findings via parser do reviewer
      local extracted
      extracted=$("${invoke_fn}_extract" "$raw" 2>/dev/null)
      if [[ -n "$extracted" ]] && echo "$extracted" | jq -e '.findings' >/dev/null 2>&1; then
        _RWR_STATUS="ran"
        _RWR_REASON="ok ($(echo "$extracted" | jq -r '.findings | length' | tr -d '\r') achados)"
        # tr -d '\r': jq no Windows emite CRLF, que invalidaria o JSON embutido
        _RWR_FINDINGS=$(echo "$extracted" | jq -c '.findings' | tr -d '\r')
        return 0
      fi
      # exit 0 mas output não-parseável
      _RWR_STATUS="failed_parse"
      _RWR_REASON="exit 0 mas output sem .findings valido"
      _RWR_FINDINGS="[]"
      return 0
    fi

    # exit != 0 → classifica
    cls=$(_classify_error "$err")
    case "$cls" in
      quota)
        _set_cooldown "$reviewer"
        _RWR_STATUS="failed_quota"
        _RWR_REASON="quota/limite esgotado; cooldown ${COOLDOWN_SECS}s ativado"
        _RWR_FINDINGS="[]"
        return 0 ;;
      context)
        _RWR_STATUS="failed_context_overflow"
        _RWR_REASON="contexto estourado; diff grande demais pro modelo"
        _RWR_FINDINGS="[]"
        return 0 ;;
      auth)
        _RWR_STATUS="failed_api"
        _RWR_REASON="erro de auth (401/403); sem retry"
        _RWR_FINDINGS="[]"
        return 0 ;;
      transient)
        if (( attempt < MAX_RETRIES )); then
          attempt=$((attempt + 1))
          sleep $(( attempt * BACKOFF_BASE )) 2>/dev/null || true
          continue
        fi
        _RWR_STATUS="failed_api"
        _RWR_REASON="erro transitorio persistente apos ${MAX_RETRIES} retries"
        _RWR_FINDINGS="[]"
        return 0 ;;
      *)
        # desconhecido: 1 retry de cortesia, depois desiste
        if (( attempt < 1 )); then
          attempt=$((attempt + 1))
          sleep "$BACKOFF_BASE" 2>/dev/null || true
          continue
        fi
        _RWR_STATUS="failed_api"
        _RWR_REASON="erro desconhecido (rc=$rc): $(head -c 160 "$err" 2>/dev/null | tr -d '\n\r')"
        _RWR_FINDINGS="[]"
        return 0 ;;
    esac
  done
}

# =====================================================================
# CODEX
# =====================================================================

_codex_invoke() {
  local raw="$1" err="$2"
  # patch flags: --full-auto removido (inexistente em codex 0.128+);
  # usa -s read-only + --skip-git-repo-check + --json + -o (last message).
  codex exec -s read-only --skip-git-repo-check --json \
    -o "$raw.last" "$_CODEX_PROMPT" > "$raw" 2>"$err"
}
_codex_invoke_extract() {
  local raw="$1"
  # 1ª escolha: arquivo da last message (limpo)
  if [[ -s "$raw.last" ]]; then
    sed -n '/{/,/}/p' "$raw.last" | jq -c '. + {reviewer:"codex"}' 2>/dev/null && return
  fi
  # fallback: último objeto com "findings" no stream JSONL
  grep -E '"findings"' "$raw" 2>/dev/null | tail -1 \
    | jq -c '. + {reviewer:"codex"}' 2>/dev/null
}

run_codex() {
  local prompt_file="$1" out_file="$2" diff_file="$3"
  _emit_status "$out_file" "codex" "skipped_no_cli" "CLI nao instalado"

  command -v codex >/dev/null 2>&1 || return 0

  if _cooldown_active "codex"; then
    _emit_status "$out_file" "codex" "skipped_quota_cooldown" "cooldown ativo apos quota esgotada"
    return 0
  fi

  if [[ -z "${OPENAI_API_KEY:-}" && ! -f "$HOME/.codex/auth.json" ]]; then
    _emit_status "$out_file" "codex" "skipped_no_auth" "sem OPENAI_API_KEY nem ~/.codex/auth.json"
    return 0
  fi

  [[ -f "$prompt_file" ]] || { _emit_status "$out_file" "codex" "failed_parse" "prompt file ausente"; return 0; }
  [[ -f "$diff_file"   ]] || { _emit_status "$out_file" "codex" "failed_parse" "diff file ausente"; return 0; }

  # diff vai INLINE no prompt — reviewers sandboxed (read-only) nao conseguem
  # ler caminhos fora do workspace (ex: /tmp/...). O reviewer ainda pode usar
  # Read/Grep no repo pra contexto, mas o diff vem garantido inline.
  _CODEX_PROMPT="$(cat "$prompt_file")

=== DIFF A REVISAR ===
$(cat "$diff_file")
=== FIM DO DIFF ==="

  _emit_status "$out_file" "codex" "running" "em execucao"
  _run_with_retry "codex" "$out_file" _codex_invoke
  _emit_status "$out_file" "codex" "$_RWR_STATUS" "$_RWR_REASON" "$_RWR_FINDINGS"
}

# =====================================================================
# GEMINI
# =====================================================================

_gemini_invoke() {
  local raw="$1" err="$2"
  # Método de auth: o gemini headless EXIGE auth declarado (settings.json ou
  # env var) — login interativo sozinho não basta. Resolvemos via env:
  #  - se GEMINI_API_KEY/GOOGLE_API_KEY já setado, gemini usa direto.
  #  - senão, se há oauth_creds.json (login OAuth feito), GOOGLE_GENAI_USE_GCA=true
  #    faz o gemini usar essas credenciais.
  local -a auth_env=()
  if [[ -z "${GEMINI_API_KEY:-}" && -z "${GOOGLE_API_KEY:-}" \
        && -f "$HOME/.gemini/oauth_creds.json" ]]; then
    auth_env=(GOOGLE_GENAI_USE_GCA=true)
  fi
  # patch flags:
  #  - --yolo trocado por --approval-mode plan (reviewer read-only).
  #  - --skip-trust: sem isso, em pasta não-confiável o gemini sobrescreve
  #    o approval-mode pra "default" e depois aborta (rc=41).
  env "${auth_env[@]}" \
    gemini -p "$_GEMINI_PROMPT" --output-format json --approval-mode plan --skip-trust \
    > "$raw" 2>"$err"
}
_gemini_invoke_extract() {
  local raw="$1" content
  # gemini --output-format json embute a resposta do modelo em .response (string).
  # Essa string é o JSON do schema — pode vir pretty-printed multi-linha e/ou
  # com code fences. Removemos fences e parseamos o content INTEIRO (sem recortar
  # por linha, que truncaria no primeiro '}').
  content=$(jq -r '.response // empty' "$raw" 2>/dev/null)
  [[ -n "$content" ]] || return 0
  content=$(printf '%s\n' "$content" | sed -e '/^[[:space:]]*```/d' | tr -d '\r')
  printf '%s' "$content" | jq -c '. + {reviewer:"gemini"}' 2>/dev/null
}

run_gemini() {
  local prompt_file="$1" out_file="$2" diff_file="$3"
  _emit_status "$out_file" "gemini" "skipped_no_cli" "CLI nao instalado"

  command -v gemini >/dev/null 2>&1 || return 0

  if _cooldown_active "gemini"; then
    _emit_status "$out_file" "gemini" "skipped_quota_cooldown" "cooldown ativo apos quota esgotada"
    return 0
  fi

  if [[ -z "${GOOGLE_API_KEY:-}" && -z "${GEMINI_API_KEY:-}" \
        && ! -f "$HOME/.gemini/oauth_creds.json" && ! -d "$HOME/.gemini" ]]; then
    _emit_status "$out_file" "gemini" "skipped_no_auth" "sem GOOGLE_API_KEY/GEMINI_API_KEY nem ~/.gemini"
    return 0
  fi

  [[ -f "$prompt_file" ]] || { _emit_status "$out_file" "gemini" "failed_parse" "prompt file ausente"; return 0; }
  [[ -f "$diff_file"   ]] || { _emit_status "$out_file" "gemini" "failed_parse" "diff file ausente"; return 0; }

  # diff INLINE — gemini sandboxed nao le caminhos fora do workspace (ex /tmp/).
  _GEMINI_PROMPT="$(cat "$prompt_file")

=== DIFF A REVISAR ===
$(cat "$diff_file")
=== FIM DO DIFF ==="

  _emit_status "$out_file" "gemini" "running" "em execucao"
  _run_with_retry "gemini" "$out_file" _gemini_invoke
  _emit_status "$out_file" "gemini" "$_RWR_STATUS" "$_RWR_REASON" "$_RWR_FINDINGS"
}

# =====================================================================
# REVERSA (slot futuro — no-op gracioso enquanto CLI não existe)
# =====================================================================

# =====================================================================
# DEEPSEEK (via API direta — usa a config do Continue/VSCode)
# Sem CLI: o reviewer recebe o diff INLINE no prompt (não inspeciona o
# codebase). Cobre lógica/contrato/regressão visíveis no próprio diff.
# =====================================================================

# Resolve credenciais DeepSeek. Prioridade:
#   1. $DEEPSEEK_API_KEY (env)
#   2. ~/.claude/.adversarial.env  (DEEPSEEK_API_KEY=...) — fora do repo
#   3. ~/.continue/config.yaml     (apiKey do 1º model provider:deepseek)
# Define: _DS_KEY _DS_MODEL _DS_BASE. Retorna 1 se não achar key.
_deepseek_creds() {
  _DS_KEY="${DEEPSEEK_API_KEY:-}"
  _DS_MODEL="${DEEPSEEK_MODEL:-deepseek-chat}"
  _DS_BASE="${DEEPSEEK_API_BASE:-https://api.deepseek.com/v1}"

  if [[ -z "$_DS_KEY" && -f "$HOME/.claude/.adversarial.env" ]]; then
    # shellcheck source=/dev/null
    source "$HOME/.claude/.adversarial.env" 2>/dev/null || true
    _DS_KEY="${DEEPSEEK_API_KEY:-$_DS_KEY}"
    _DS_MODEL="${DEEPSEEK_MODEL:-$_DS_MODEL}"
    _DS_BASE="${DEEPSEEK_API_BASE:-$_DS_BASE}"
  fi

  if [[ -z "$_DS_KEY" && -f "$HOME/.continue/config.yaml" ]]; then
    # Parse pure-bash do bloco deepseek (evita python — no Windows o python
    # nativo não lê paths POSIX). YAML simples: chave: valor por linha.
    local cfg="$HOME/.continue/config.yaml" in_ds=0 line k v
    while IFS= read -r line || [[ -n "$line" ]]; do
      line="${line%$'\r'}"
      case "$line" in
        *"provider:"*"deepseek"*) in_ds=1 ;;
        "  - name:"*|"- name:"*)   [[ "$in_ds" -eq 1 ]] && in_ds=2 ;;
      esac
      if [[ "$in_ds" -ge 1 ]]; then
        k="${line#"${line%%[![:space:]]*}"}"          # trim left
        case "$k" in
          apiKey:*)  [[ -z "$_DS_KEY"   ]] && _DS_KEY="$(  echo "${k#apiKey:}"  | tr -d ' "'"'"'\r')" ;;
          model:*)   [[ "$in_ds" -ge 1 && "$_DS_MODEL" == "deepseek-chat" ]] && _DS_MODEL="$(echo "${k#model:}" | tr -d ' "'"'"'\r')" ;;
          apiBase:*) _DS_BASE="$(echo "${k#apiBase:}" | tr -d ' "'"'"'\r')" ;;
        esac
      fi
      # para após sair do bloco models do deepseek se já achou key
      [[ -n "$_DS_KEY" ]] && break
    done < "$cfg"
  fi

  [[ -n "$_DS_KEY" ]]
}

_deepseek_invoke() {
  local raw="$1" err="$2"
  local body_file="$raw.body" http
  # jq -c (compacto) + tr -d '\r' (jq emite CRLF no Windows -> corrompe o POST).
  # Body vai pra arquivo e curl usa -d @file (evita mangling via shell var).
  jq -cn --arg m "$_DS_MODEL" --arg p "$_DEEPSEEK_PROMPT" \
    '{model:$m, messages:[{role:"user",content:$p}], temperature:0.2, max_tokens:1500}' \
    2>"$err" | tr -d '\r' > "$body_file"
  [[ -s "$body_file" ]] || { echo "falha ao montar body JSON" >> "$err"; return 1; }

  http=$(curl -s -m 120 -o "$raw" -w '%{http_code}' \
    -H "Authorization: Bearer $_DS_KEY" \
    -H "Content-Type: application/json" \
    -d "@$body_file" "$_DS_BASE/chat/completions" 2>>"$err")
  rm -f "$body_file" 2>/dev/null || true

  if [[ -z "$http" || "$http" == "000" ]]; then
    echo "network error / timeout" >> "$err"; return 1
  fi
  if [[ "$http" -ge 400 ]]; then
    cat "$raw" >> "$err" 2>/dev/null
    echo "HTTP $http" >> "$err"
    return 1
  fi
  return 0
}
_deepseek_invoke_extract() {
  local raw="$1" content
  # resposta da API -> .choices[0].message.content -> JSON do schema embutido.
  # O content costuma ser JSON limpo (pretty-printed multi-linha). Removemos
  # eventuais code fences e parseamos o content INTEIRO (sem recortar por linha,
  # que truncaria no primeiro '}'). O reviewer name vem de $_DS_REVIEWER_NAME
  # pra suportar tanto "deepseek" (review) quanto "deepseek-qa" (QA).
  content=$(jq -r '.choices[0].message.content // empty' "$raw" 2>/dev/null)
  [[ -n "$content" ]] || return 0
  content=$(printf '%s\n' "$content" | sed -e '/^[[:space:]]*```/d' | tr -d '\r')
  printf '%s' "$content" | jq -c --arg rv "${_DS_REVIEWER_NAME:-deepseek}" '. + {reviewer:$rv}' 2>/dev/null
}

# Núcleo compartilhado: review adversarial e QA usam a mesma infra DeepSeek,
# só mudam o nome do reviewer e o prompt.
# _run_deepseek_common <reviewer_name> <prompt_file> <out_file> <diff_file>
_run_deepseek_common() {
  local reviewer="$1" prompt_file="$2" out_file="$3" diff_file="$4"
  _DS_REVIEWER_NAME="$reviewer"
  _emit_status "$out_file" "$reviewer" "skipped_no_auth" "sem credencial DeepSeek"

  command -v curl >/dev/null 2>&1 || {
    _emit_status "$out_file" "$reviewer" "skipped_no_cli" "curl nao instalado"
    return 0
  }

  if _cooldown_active "$reviewer"; then
    _emit_status "$out_file" "$reviewer" "skipped_quota_cooldown" "cooldown ativo apos quota esgotada"
    return 0
  fi

  if ! _deepseek_creds; then
    _emit_status "$out_file" "$reviewer" "skipped_no_auth" \
      "sem DEEPSEEK_API_KEY, ~/.claude/.adversarial.env nem deepseek em ~/.continue/config.yaml"
    return 0
  fi

  [[ -f "$prompt_file" ]] || { _emit_status "$out_file" "$reviewer" "failed_parse" "prompt file ausente"; return 0; }
  [[ -f "$diff_file"   ]] || { _emit_status "$out_file" "$reviewer" "failed_parse" "diff file ausente"; return 0; }

  # diff vai INLINE no prompt (DeepSeek via API não tem ferramentas de leitura)
  _DEEPSEEK_PROMPT="$(cat "$prompt_file")

=== DIFF A REVISAR ===
$(cat "$diff_file")
=== FIM DO DIFF ==="

  _emit_status "$out_file" "$reviewer" "running" "em execucao"
  _run_with_retry "$reviewer" "$out_file" _deepseek_invoke
  _emit_status "$out_file" "$reviewer" "$_RWR_STATUS" "$_RWR_REASON" "$_RWR_FINDINGS"
}

# Reviewer adversarial: ataca bugs/contrato/regressão visíveis no diff.
run_deepseek() {
  local prompt_file="$1" out_file="$2" diff_file="$3"
  _run_deepseek_common "deepseek" "$prompt_file" "$out_file" "$diff_file"
}

# Reviewer de QA: ataca lacunas de teste/cobertura no diff.
run_deepseek_qa() {
  local prompt_file="$1" out_file="$2" diff_file="$3"
  _run_deepseek_common "deepseek-qa" "$prompt_file" "$out_file" "$diff_file"
}

run_reversa() {
  local diff_file="$1" out_file="$2"
  _emit_status "$out_file" "reversa" "skipped_no_cli" "CLI nao instalado"

  command -v reversa >/dev/null 2>&1 || return 0

  local root spec
  root=$(git rev-parse --show-toplevel 2>/dev/null) || { return 0; }
  spec="$root/.reversa/spec.md"
  [[ -f "$spec" ]] || {
    _emit_status "$out_file" "reversa" "skipped_no_auth" "sem .reversa/spec.md no repo"
    return 0
  }

  _emit_status "$out_file" "reversa" "running" "em execucao"
  local raw="$out_file.raw" err="$out_file.err"
  if reversa verify-impl --spec "$spec" --diff "$diff_file" --format json \
       > "$raw" 2>"$err"; then
    if jq -e '.findings' "$raw" >/dev/null 2>&1; then
      local findings
      findings=$(jq -c '.findings' "$raw")
      _emit_status "$out_file" "reversa" "ran" "ok" "$findings"
      return 0
    fi
    _emit_status "$out_file" "reversa" "failed_parse" "output sem .findings valido"
    return 0
  fi

  local cls; cls=$(_classify_error "$err")
  case "$cls" in
    quota)   _set_cooldown "reversa"
             _emit_status "$out_file" "reversa" "failed_quota" "quota esgotada; cooldown ativado" ;;
    context) _emit_status "$out_file" "reversa" "failed_context_overflow" "contexto estourado" ;;
    auth)    _emit_status "$out_file" "reversa" "failed_api" "erro de auth" ;;
    *)       _emit_status "$out_file" "reversa" "failed_api" "erro ($(head -c 120 "$err" 2>/dev/null | tr -d '\n\r'))" ;;
  esac
}
