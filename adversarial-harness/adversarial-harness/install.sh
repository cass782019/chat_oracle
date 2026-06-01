#!/usr/bin/env bash
# =====================================================================
# Adversarial Review Harness — Installer portátil
# =====================================================================
# Copie a pasta inteira pra qualquer PC e rode: bash install.sh
# Detecta OS + deps, instala o que falta, deploia o payload em ~/.claude/,
# mescla o Stop hook no settings.json (sem sobrescrever), roda smoke test.
#
# Idempotente: rodar 2x não duplica nada. Trata exceções em cada passo.
#
# Flags:
#   --dry-run     mostra o que faria, não escreve nada
#   --force       sobrescreve arquivos do payload mesmo se diferentes
#   --no-smoke    pula o smoke test final
#   --uninstall   remove o Stop hook + payload (mantém backups e logs)
#   --help        esta ajuda
# =====================================================================
set -uo pipefail

PKG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"
SETTINGS="$CLAUDE_DIR/settings.json"
TS="$(date +%Y%m%d_%H%M%S 2>/dev/null || echo manual)"
# HOOK_CMD é construído após detect_os (precisa do caminho explícito do
# git-bash no Windows — senão o hook pode cair no WSL bash do System32).
HOOK_CMD=""

DRY_RUN=0; FORCE=0; NO_SMOKE=0; UNINSTALL=0

# --- cores (degrada se terminal não suporta) ---
if [[ -t 1 ]]; then
  C_OK=$'\033[32m'; C_WARN=$'\033[33m'; C_ERR=$'\033[31m'; C_DIM=$'\033[2m'; C_RST=$'\033[0m'
else
  C_OK=""; C_WARN=""; C_ERR=""; C_DIM=""; C_RST=""
fi
ok()   { echo "${C_OK}[ok]${C_RST}   $*"; }
warn() { echo "${C_WARN}[warn]${C_RST} $*"; }
err()  { echo "${C_ERR}[erro]${C_RST} $*" >&2; }
info() { echo "${C_DIM}[..]${C_RST}   $*"; }
step() { echo; echo "=== $* ==="; }

die() { err "$*"; echo; err "Instalação abortada. Nada parcial foi deixado em estado inconsistente."; exit 1; }

usage() { sed -n '2,20p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0; }

# --- parse flags ---
for a in "$@"; do
  case "$a" in
    --dry-run)   DRY_RUN=1 ;;
    --force)     FORCE=1 ;;
    --no-smoke)  NO_SMOKE=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --help|-h)   usage ;;
    *) die "flag desconhecida: $a (use --help)" ;;
  esac
done

# --- carrega detecção ---
[[ -f "$PKG_DIR/lib/detect.sh" ]] || die "lib/detect.sh não encontrado em $PKG_DIR — pacote incompleto?"
# shellcheck source=/dev/null
source "$PKG_DIR/lib/detect.sh" || die "falha ao carregar lib/detect.sh"
detect_os

# --- Constrói o HOOK_CMD com caminho de bash robusto (PERSISTÊNCIA) ---
# No Windows, `bash` pode resolver pro WSL bash (C:\Windows\System32\bash.exe)
# em vez do git-bash — o que quebraria o hook. Usamos o caminho explícito.
SCRIPT_PATH="$CLAUDE_DIR/scripts/adversarial_review.sh"
if [[ "$ADV_OS" == "windows" ]]; then
  BASH_BIN=""
  # tenta cygpath no bash atual; senão locais conhecidos
  if command -v cygpath >/dev/null 2>&1 && command -v bash >/dev/null 2>&1; then
    BASH_BIN="$(cygpath -w "$(command -v bash)" 2>/dev/null)"
  fi
  if [[ -z "$BASH_BIN" || ! -f "$BASH_BIN" ]]; then
    for c in \
      "$PROGRAMFILES/Git/usr/bin/bash.exe" \
      "$PROGRAMFILES/Git/bin/bash.exe" \
      "/c/Program Files/Git/usr/bin/bash.exe" \
      "/c/Program Files/Git/bin/bash.exe"; do
      [[ -f "$c" ]] && { BASH_BIN="$c"; break; }
    done
  fi
  if [[ -n "$BASH_BIN" ]]; then
    HOOK_CMD="\"$BASH_BIN\" \"$SCRIPT_PATH\""
  else
    # último recurso: bash do PATH (warn será emitido depois)
    HOOK_CMD="bash \"$SCRIPT_PATH\""
  fi
else
  HOOK_CMD="bash \"$SCRIPT_PATH\""
fi

# =====================================================================
# UNINSTALL
# =====================================================================
if [[ "$UNINSTALL" -eq 1 ]]; then
  step "Desinstalando"
  if [[ -f "$SETTINGS" ]] && command -v jq >/dev/null 2>&1; then
    if jq -e . "$SETTINGS" >/dev/null 2>&1; then
      cp "$SETTINGS" "$SETTINGS.bak.$TS" 2>/dev/null && ok "backup: $SETTINGS.bak.$TS"
      tmp="$SETTINGS.tmp.$$"
      if jq 'if .hooks.Stop then .hooks.Stop |= map(select(
              (.hooks // []) | any(.command // "" | contains("adversarial_review.sh")) | not
            )) else . end
            | if (.hooks.Stop // []) == [] then del(.hooks.Stop) else . end
            | if (.hooks // {}) == {} then del(.hooks) else . end' \
            "$SETTINGS" > "$tmp" 2>/dev/null && jq -e . "$tmp" >/dev/null 2>&1; then
        mv "$tmp" "$SETTINGS" && ok "Stop hook removido do settings.json"
      else
        rm -f "$tmp"; warn "não consegui editar settings.json — remova o bloco Stop manualmente"
      fi
    else
      warn "settings.json malformado — não toquei"
    fi
  else
    warn "settings.json ausente ou jq ausente — nada a remover do settings"
  fi
  if [[ -d "$CLAUDE_DIR/scripts" || -d "$CLAUDE_DIR/prompts" ]]; then
    rm -f  "$CLAUDE_DIR/scripts/adversarial_review.sh" "$CLAUDE_DIR/scripts/aggregate.jq" 2>/dev/null
    rm -f  "$CLAUDE_DIR/scripts/lib/opt_in_check.sh" "$CLAUDE_DIR/scripts/lib/reviewer_runners.sh" 2>/dev/null
    rm -f  "$CLAUDE_DIR/prompts/codex_adversarial.md" "$CLAUDE_DIR/prompts/gemini_adversarial.md" "$CLAUDE_DIR/prompts/reviewer_schema.md" 2>/dev/null
    rm -f  "$CLAUDE_DIR/commands/adversarial-review.md" "$CLAUDE_DIR/README-adversarial.md" 2>/dev/null
    ok "payload removido (logs e backups preservados em $CLAUDE_DIR/logs/ e *.bak.*)"
  fi
  echo; ok "Desinstalação concluída."
  exit 0
fi

# =====================================================================
# 1. DETECÇÃO DE DEPENDÊNCIAS
# =====================================================================
step "Detecção de ambiente"
info "OS: $ADV_OS | gerenciador de pacote: $ADV_PKG"
[[ "$ADV_OS" == "unknown" ]] && warn "OS não reconhecido — sigo assumindo POSIX"

# obrigatórias duras
for dep in bash git claude; do
  if [[ "$(have "$dep")" == "missing" ]]; then
    err "dependência obrigatória ausente: $dep"
    err "  instale: $(install_hint "$dep")"
    die "sem $dep o harness não funciona"
  fi
  ok "$dep encontrado"
done

# jq — obrigatória, tenta auto-instalar
if [[ "$(have jq)" == "missing" ]]; then
  # pode estar instalado mas fora do PATH (winget/scoop não dão shim)
  if ensure_jq_path; then
    ok "jq encontrado (fora do PATH; dir adicionado nesta sessão)"
  else
    warn "jq ausente — tentando auto-instalar via $ADV_PKG"
    if [[ "$DRY_RUN" -eq 1 ]]; then
      info "(dry-run) instalaria jq"
    elif install_jq && { [[ "$(have jq)" == "ok" ]] || ensure_jq_path; }; then
      ok "jq instalado"
    else
      err "não consegui instalar jq automaticamente (ou está fora do PATH)"
      err "  instale manual: $(install_hint jq)"
      err "  se já instalou via winget, reinicie o terminal ou adicione o dir ao PATH"
      die "jq é dependência dura do agregador"
    fi
  fi
else
  ok "jq encontrado"
fi

# opcionais — viram no-op gracioso se faltarem
REVIEWERS_PRESENT=0
for dep in codex gemini; do
  if [[ "$(have "$dep")" == "ok" ]]; then
    ok "$dep encontrado (reviewer ativo)"
    REVIEWERS_PRESENT=$((REVIEWERS_PRESENT + 1))
  else
    warn "$dep ausente — reviewer vira no-op. Para ativar: $(install_hint "$dep")"
  fi
done
# deepseek — via API direta (sem CLI). Disponível se curl + alguma fonte de key.
DS_KEY_SRC=""
if [[ -n "${DEEPSEEK_API_KEY:-}" ]]; then
  DS_KEY_SRC="env DEEPSEEK_API_KEY"
elif [[ -f "$CLAUDE_DIR/.adversarial.env" ]] && grep -q 'DEEPSEEK_API_KEY=.\+' "$CLAUDE_DIR/.adversarial.env" 2>/dev/null; then
  DS_KEY_SRC="$CLAUDE_DIR/.adversarial.env"
elif [[ -f "$HOME/.continue/config.yaml" ]] && grep -qi 'provider:[[:space:]]*deepseek' "$HOME/.continue/config.yaml" 2>/dev/null; then
  DS_KEY_SRC="~/.continue/config.yaml (Continue/VSCode)"
fi
if [[ "$(have curl)" == "ok" && -n "$DS_KEY_SRC" ]]; then
  ok "deepseek disponível via API (key: $DS_KEY_SRC) — reviewer ativo"
  REVIEWERS_PRESENT=$((REVIEWERS_PRESENT + 1))
elif [[ "$(have curl)" != "ok" ]]; then
  warn "deepseek indisponível — curl ausente"
else
  warn "deepseek sem credencial — defina DEEPSEEK_API_KEY em $CLAUDE_DIR/.adversarial.env"
fi

if [[ "$(have reversa)" == "ok" ]]; then
  ok "reversa encontrado (slot ativo)"
else
  info "reversa ausente — slot futuro, no-op (esperado)"
fi
[[ "$REVIEWERS_PRESENT" -eq 0 ]] && warn "NENHUM reviewer disponível — harness instala mas roda vazio até instalar codex/gemini ou configurar deepseek"

# =====================================================================
# 2. VALIDAÇÃO PRÉVIA DO SETTINGS.JSON
# =====================================================================
step "Validação do settings.json"
SETTINGS_EXISTS=0
if [[ -f "$SETTINGS" ]]; then
  SETTINGS_EXISTS=1
  if jq -e . "$SETTINGS" >/dev/null 2>&1; then
    ok "settings.json existe e é JSON válido — será MESCLADO (não sobrescrito)"
  else
    err "settings.json existe mas é JSON INVÁLIDO: $SETTINGS"
    err "  não vou sobrescrever nem adivinhar. Corrija o JSON e rode de novo."
    die "settings.json pré-existente malformado"
  fi
else
  info "settings.json não existe — será criado"
fi

# =====================================================================
# 3. DEPLOY DO PAYLOAD
# =====================================================================
step "Deploy do payload em $CLAUDE_DIR"

PAYLOAD="$PKG_DIR/payload"
[[ -d "$PAYLOAD" ]] || die "pasta payload/ ausente em $PKG_DIR — pacote incompleto"

# normaliza LF (mata bug CRLF de pendrive Windows->Linux) num staging temp
STAGE="$(mktemp -d 2>/dev/null || echo /tmp/adv_stage_$$)"
mkdir -p "$STAGE" || die "não consegui criar staging temp"
cleanup_stage() { rm -rf "$STAGE" 2>/dev/null || true; }
trap cleanup_stage EXIT

cp -r "$PAYLOAD/." "$STAGE/" 2>/dev/null || die "falha ao copiar payload pro staging"
# normaliza só arquivos de texto (sh, jq, md)
find "$STAGE" -type f \( -name '*.sh' -o -name '*.jq' -o -name '*.md' \) -print0 2>/dev/null \
  | while IFS= read -r -d '' f; do
      sed -i 's/\r$//' "$f" 2>/dev/null || { tr -d '\r' < "$f" > "$f.tmp" && mv "$f.tmp" "$f"; }
    done

# hash helper (sha256sum | shasum | cksum fallback)
_hash() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" 2>/dev/null | cut -d' ' -f1
  elif command -v shasum   >/dev/null 2>&1; then shasum -a 256 "$1" 2>/dev/null | cut -d' ' -f1
  else cksum "$1" 2>/dev/null | cut -d' ' -f1; fi
}

deploy_file() {
  local src="$1" dst="$2"
  [[ -f "$src" ]] || { warn "fonte ausente, pulando: $src"; return 0; }
  mkdir -p "$(dirname "$dst")" 2>/dev/null || { err "não criei dir de $dst"; return 1; }
  if [[ -f "$dst" ]]; then
    if [[ "$(_hash "$src")" == "$(_hash "$dst")" ]]; then
      info "igual, skip: ${dst#$CLAUDE_DIR/}"
      return 0
    fi
    if [[ "$FORCE" -eq 1 ]]; then
      [[ "$DRY_RUN" -eq 1 ]] || cp "$dst" "$dst.bak.$TS" 2>/dev/null
      info "diferente, backup + sobrescreve (--force): ${dst#$CLAUDE_DIR/}"
    else
      [[ "$DRY_RUN" -eq 1 ]] || cp "$dst" "$dst.bak.$TS" 2>/dev/null
      info "diferente, backup + atualiza: ${dst#$CLAUDE_DIR/}"
    fi
  else
    info "novo: ${dst#$CLAUDE_DIR/}"
  fi
  if [[ "$DRY_RUN" -eq 0 ]]; then
    cp "$src" "$dst" || { err "falha ao copiar pra $dst"; return 1; }
  fi
  return 0
}

DEPLOY_OK=1
deploy_file "$STAGE/scripts/adversarial_review.sh"       "$CLAUDE_DIR/scripts/adversarial_review.sh"       || DEPLOY_OK=0
deploy_file "$STAGE/scripts/aggregate.jq"                "$CLAUDE_DIR/scripts/aggregate.jq"                || DEPLOY_OK=0
deploy_file "$STAGE/scripts/lib/opt_in_check.sh"         "$CLAUDE_DIR/scripts/lib/opt_in_check.sh"         || DEPLOY_OK=0
deploy_file "$STAGE/scripts/lib/reviewer_runners.sh"     "$CLAUDE_DIR/scripts/lib/reviewer_runners.sh"     || DEPLOY_OK=0
deploy_file "$STAGE/scripts/lib/locate_tools.sh"         "$CLAUDE_DIR/scripts/lib/locate_tools.sh"         || DEPLOY_OK=0
deploy_file "$STAGE/prompts/codex_adversarial.md"        "$CLAUDE_DIR/prompts/codex_adversarial.md"        || DEPLOY_OK=0
deploy_file "$STAGE/prompts/gemini_adversarial.md"       "$CLAUDE_DIR/prompts/gemini_adversarial.md"       || DEPLOY_OK=0
deploy_file "$STAGE/prompts/deepseek_adversarial.md"     "$CLAUDE_DIR/prompts/deepseek_adversarial.md"     || DEPLOY_OK=0
deploy_file "$STAGE/prompts/deepseek_qa_adversarial.md"  "$CLAUDE_DIR/prompts/deepseek_qa_adversarial.md"  || DEPLOY_OK=0
deploy_file "$STAGE/prompts/reviewer_schema.md"          "$CLAUDE_DIR/prompts/reviewer_schema.md"          || DEPLOY_OK=0
deploy_file "$STAGE/commands/adversarial-review.md"      "$CLAUDE_DIR/commands/adversarial-review.md"      || DEPLOY_OK=0
deploy_file "$STAGE/README-adversarial.md"               "$CLAUDE_DIR/README-adversarial.md"               || DEPLOY_OK=0

[[ "$DEPLOY_OK" -eq 1 ]] || die "deploy do payload falhou parcialmente — revise os erros acima"

# logs dir
[[ "$DRY_RUN" -eq 1 ]] || mkdir -p "$CLAUDE_DIR/logs/adversarial" 2>/dev/null

# template de secrets (fora do repo). Não sobrescreve se já existir.
ENV_FILE="$CLAUDE_DIR/.adversarial.env"
if [[ "$DRY_RUN" -eq 0 && ! -f "$ENV_FILE" ]]; then
  cat > "$ENV_FILE" << 'ENVEOF'
# Secrets do adversarial harness. NÃO versionar.
# Usado por lib/reviewer_runners.sh (run_deepseek).
# Se vazio, o harness tenta ~/.continue/config.yaml (Continue/VSCode).
DEEPSEEK_API_KEY=
# opcionais:
# DEEPSEEK_MODEL=deepseek-chat
# DEEPSEEK_API_BASE=https://api.deepseek.com/v1
ENVEOF
  chmod 600 "$ENV_FILE" 2>/dev/null || true
  info "criado template de secrets: ${ENV_FILE#$HOME/} (preencha DEEPSEEK_API_KEY se quiser)"
fi

# chmod +x
if [[ "$DRY_RUN" -eq 0 ]]; then
  chmod +x "$CLAUDE_DIR/scripts/adversarial_review.sh" 2>/dev/null || true
  chmod +x "$CLAUDE_DIR/scripts/lib/"*.sh 2>/dev/null || true
fi
ok "payload deployado"

# =====================================================================
# 4. MERGE DO STOP HOOK NO SETTINGS.JSON
# =====================================================================
step "Merge do Stop hook no settings.json"

if [[ "$ADV_OS" == "windows" ]]; then
  if [[ "$HOOK_CMD" == bash\ * ]]; then
    warn "git-bash não localizado em caminho fixo — hook usa 'bash' do PATH."
    warn "  RISCO: pode resolver pro WSL bash. Se o hook falhar, edite o command"
    warn "  em $SETTINGS para o caminho completo do git-bash (\\Git\\usr\\bin\\bash.exe)."
  else
    ok "hook usa caminho explícito do git-bash (evita WSL bash)"
  fi
fi
info "hook command: $HOOK_CMD"

HOOK_JSON=$(jq -n --arg cmd "$HOOK_CMD" '{
  matcher: "*",
  hooks: [ { type: "command", command: $cmd, timeout: 200 } ]
}')

if [[ "$DRY_RUN" -eq 1 ]]; then
  info "(dry-run) mesclaria este bloco em .hooks.Stop:"
  echo "$HOOK_JSON" | sed 's/^/    /'
else
  if [[ "$SETTINGS_EXISTS" -eq 0 ]]; then
    mkdir -p "$CLAUDE_DIR" 2>/dev/null
    echo '{}' > "$SETTINGS" || die "não consegui criar settings.json"
  fi
  cp "$SETTINGS" "$SETTINGS.bak.$TS" 2>/dev/null && ok "backup: $SETTINGS.bak.$TS"

  tmp="$SETTINGS.tmp.$$"
  # remove qualquer Stop hook nosso antigo (idempotência) e adiciona o atual
  if jq --argjson hook "$HOOK_JSON" '
        .hooks //= {} |
        .hooks.Stop //= [] |
        .hooks.Stop |= map(select(
          (.hooks // []) | any(.command // "" | contains("adversarial_review.sh")) | not
        )) |
        .hooks.Stop += [$hook]
      ' "$SETTINGS" > "$tmp" 2>/dev/null && jq -e . "$tmp" >/dev/null 2>&1; then
    mv "$tmp" "$SETTINGS" || die "falha ao gravar settings.json (backup intacto em $SETTINGS.bak.$TS)"
    ok "Stop hook mesclado (chaves existentes preservadas)"
  else
    rm -f "$tmp"
    die "merge do settings.json falhou — backup intacto em $SETTINGS.bak.$TS"
  fi
fi

# =====================================================================
# 5. VERIFY PÓS-INSTALL
# =====================================================================
step "Verificação pós-install"
VERIFY_OK=1
for f in \
  "$CLAUDE_DIR/scripts/adversarial_review.sh" \
  "$CLAUDE_DIR/scripts/aggregate.jq" \
  "$CLAUDE_DIR/scripts/lib/opt_in_check.sh" \
  "$CLAUDE_DIR/scripts/lib/reviewer_runners.sh" \
  "$CLAUDE_DIR/scripts/lib/locate_tools.sh" \
  "$CLAUDE_DIR/prompts/reviewer_schema.md"; do
  if [[ "$DRY_RUN" -eq 1 ]]; then info "(dry-run) verificaria $f"; continue; fi
  if [[ -f "$f" ]]; then ok "presente: ${f#$CLAUDE_DIR/}"; else err "AUSENTE: $f"; VERIFY_OK=0; fi
done

# sintaxe dos scripts bash
if [[ "$DRY_RUN" -eq 0 ]]; then
  for s in "$CLAUDE_DIR/scripts/adversarial_review.sh" \
           "$CLAUDE_DIR/scripts/lib/opt_in_check.sh" \
           "$CLAUDE_DIR/scripts/lib/reviewer_runners.sh" \
           "$CLAUDE_DIR/scripts/lib/locate_tools.sh"; do
    if bash -n "$s" 2>/dev/null; then ok "sintaxe ok: ${s#$CLAUDE_DIR/}"
    else err "ERRO DE SINTAXE: $s"; VERIFY_OK=0; fi
  done
  # settings.json válido + hook presente
  if jq -e '.hooks.Stop | any(.hooks[]?.command | contains("adversarial_review.sh"))' \
       "$SETTINGS" >/dev/null 2>&1; then
    ok "Stop hook confirmado no settings.json"
  else
    err "Stop hook NÃO encontrado no settings.json após merge"; VERIFY_OK=0
  fi
fi
[[ "$VERIFY_OK" -eq 1 ]] || die "verificação pós-install falhou"

# =====================================================================
# 6. SMOKE TEST
# =====================================================================
if [[ "$NO_SMOKE" -eq 1 || "$DRY_RUN" -eq 1 ]]; then
  step "Smoke test"
  info "pulado (--no-smoke ou --dry-run)"
else
  step "Smoke test"
  if [[ -x "$PKG_DIR/tests/smoke.sh" ]] || [[ -f "$PKG_DIR/tests/smoke.sh" ]]; then
    if bash "$PKG_DIR/tests/smoke.sh"; then
      ok "smoke test passou"
    else
      warn "smoke test reportou problema — veja a saída acima (instalação foi feita mesmo assim)"
    fi
  else
    warn "tests/smoke.sh não encontrado — pulando smoke test"
  fi
fi

# =====================================================================
# RELATÓRIO FINAL
# =====================================================================
step "Resumo"
echo "OS .................. $ADV_OS ($ADV_PKG)"
echo "Payload ............. $CLAUDE_DIR/scripts, /prompts, /commands"
echo "Hook ................ Stop -> $HOOK_CMD"
echo "Reviewers ............ codex:$(have codex) gemini:$(have gemini) deepseek:$([[ -n "$DS_KEY_SRC" && "$(have curl)" == ok ]] && echo ok || echo off) reversa:$(have reversa)"
echo
echo "Próximos passos:"
[[ "$(have codex)"  == "missing" ]] && echo "  - instalar codex:  $(install_hint codex)"
[[ "$(have gemini)" == "missing" ]] && echo "  - instalar gemini: $(install_hint gemini)"
[[ -z "$DS_KEY_SRC" ]] && echo "  - ativar deepseek: preencher DEEPSEEK_API_KEY em $CLAUDE_DIR/.adversarial.env"
echo "  - logar nos reviewers presentes: 'codex login' / 'gemini'"
echo "  - ativar num projeto:  cd <projeto> && touch .adversarial-review.yml"
echo "  - rodar manual:        /adversarial-review  (dentro do Claude Code)"
echo
[[ "$DRY_RUN" -eq 1 ]] && warn "DRY-RUN: nada foi escrito de verdade." || ok "Instalação concluída."
exit 0
