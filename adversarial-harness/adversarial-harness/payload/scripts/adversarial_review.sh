#!/usr/bin/env bash
# Stop hook do Claude Code: revisão adversarial paralela.
# Entrada: JSON via stdin (metadata do turno — logada, não usada no MVP).
# Saída: stdout com {"decision":"block",...} + exit 2 se bloquear; senão exit 0.
#
# Garantia central: NUNCA trava o Claude Code. Qualquer erro de infra
# (jq ausente, libs faltando, git quebrado, agregador falhando) → exit 0.
set -uo pipefail

# === Tunables ===
SIZE_MIN="${ADV_SIZE_MIN:-10}"
SIZE_MAX="${ADV_SIZE_MAX:-2000}"
THROTTLE_SECS="${ADV_THROTTLE_SECS:-30}"
WATCHDOG_SECS="${ADV_WATCHDOG_SECS:-180}"

CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"
SCRIPTS_DIR="$CLAUDE_DIR/scripts"

# --- Fail-safe: qualquer erro não tratado vira exit 0 silencioso ---
_panic_exit0() {
  # usado quando algo essencial falta; loga se possível, não bloqueia turno
  [[ -n "${LOG_DIR:-}" ]] && echo "panic: $*" > "$LOG_DIR/panic.txt" 2>/dev/null || true
  exit 0
}
trap '_panic_exit0 "trap ERR/EXIT inesperado"' ERR

# === Carrega libs ===
for lib in "$SCRIPTS_DIR/lib/locate_tools.sh" \
           "$SCRIPTS_DIR/lib/opt_in_check.sh" \
           "$SCRIPTS_DIR/lib/reviewer_runners.sh"; do
  [[ -f "$lib" ]] || _panic_exit0 "lib ausente: $lib"
  # shellcheck source=/dev/null
  source "$lib" || _panic_exit0 "falha ao carregar lib: $lib"
done

# === Descoberta de tools em runtime (PERSISTÊNCIA) ===
# O hook pode rodar com PATH stale. ensure_tools_path re-descobre
# jq/codex/gemini/curl em locais conhecidos antes de checar dependências.
ensure_tools_path

# === Dependências de infra ===
command -v jq  >/dev/null 2>&1 || _panic_exit0 "jq ausente (dependencia dura, nao achei nem com ensure_tools_path)"
command -v git >/dev/null 2>&1 || _panic_exit0 "git ausente"

[[ -f "$SCRIPTS_DIR/aggregate.jq" ]] || _panic_exit0 "aggregate.jq ausente"

# === Setup de diretórios ===
TS=$(date +%Y%m%d_%H%M%S 2>/dev/null || echo "unknown")
WORK_DIR="/tmp/adv_review/$TS"
LOG_DIR="$CLAUDE_DIR/logs/adversarial/$TS"
mkdir -p "$WORK_DIR" "$LOG_DIR" 2>/dev/null || _panic_exit0 "nao consegui criar work/log dirs"

# Symlink "CURRENT" pra prompts referenciarem caminho estável.
# Fallback Windows: se symlink falhar (privilégio), os prompts ainda
# funcionam porque WORK_DIR é passado; mas mantemos CURRENT por compat.
if ! ln -sfn "$WORK_DIR" /tmp/adv_review/CURRENT 2>/dev/null; then
  rm -rf /tmp/adv_review/CURRENT 2>/dev/null || true
  cp -r "$WORK_DIR" /tmp/adv_review/CURRENT 2>/dev/null || true
fi

DIFF_FILE="$WORK_DIR/diff.patch"

# Drena stdin (hook input) pra evitar broken pipe
cat > "$LOG_DIR/hook_input.json" 2>/dev/null || true

# === Gates ===

if ! opt_in_check; then
  echo "skip: projeto nao optou (sem .adversarial-review.yml)" > "$LOG_DIR/skipped.txt"
  exit 0
fi

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "skip: nao e repositorio git" > "$LOG_DIR/skipped.txt"
  exit 0
fi

if ! git diff HEAD > "$DIFF_FILE" 2>/dev/null; then
  # repo sem HEAD (nenhum commit) ou git diff falhou → tenta diff staged
  git diff --cached > "$DIFF_FILE" 2>/dev/null || : > "$DIFF_FILE"
fi

if [[ ! -s "$DIFF_FILE" ]]; then
  echo "skip: diff vazio" > "$LOG_DIR/skipped.txt"
  exit 0
fi

LINES=$(wc -l < "$DIFF_FILE" 2>/dev/null | tr -d ' ' || echo 0)
if [[ ! "$LINES" =~ ^[0-9]+$ ]]; then LINES=0; fi
# Size gate vira soft: codex/gemini/reversa respeitam [SIZE_MIN,SIZE_MAX];
# deepseek + deepseek-qa rodam SEMPRE (qualquer tamanho de diff > 0 linhas).
DEEPSEEK_ONLY=0
if [[ "$LINES" -lt "$SIZE_MIN" || "$LINES" -gt "$SIZE_MAX" ]]; then
  DEEPSEEK_ONLY=1
  echo "size_gate: diff $LINES linhas fora de [$SIZE_MIN,$SIZE_MAX] - rodando apenas DeepSeek" > "$LOG_DIR/size_gate.txt"
fi

LAST_RUN="$CLAUDE_DIR/logs/adversarial/.last_run"
NOW=$(date +%s 2>/dev/null || echo 0)
if [[ -f "$LAST_RUN" ]]; then
  LAST=$(cat "$LAST_RUN" 2>/dev/null || echo 0)
  [[ "$LAST" =~ ^[0-9]+$ ]] || LAST=0
  if (( NOW - LAST < THROTTLE_SECS )); then
    echo "skip: throttle (<${THROTTLE_SECS}s desde ultima run)" > "$LOG_DIR/skipped.txt"
    exit 0
  fi
fi
echo "$NOW" > "$LAST_RUN" 2>/dev/null || true

# A partir daqui erros de reviewer NÃO devem matar o orquestrador.
trap - ERR

# === Fan-out paralelo ===

PID_C="" PID_G="" PID_R=""
if [[ "$DEEPSEEK_ONLY" -eq 1 ]]; then
  _emit_status "$WORK_DIR/codex.json"   "codex"   "skipped_size_gate" "diff $LINES linhas fora de [$SIZE_MIN,$SIZE_MAX]"
  _emit_status "$WORK_DIR/gemini.json"  "gemini"  "skipped_size_gate" "diff $LINES linhas fora de [$SIZE_MIN,$SIZE_MAX]"
  _emit_status "$WORK_DIR/reversa.json" "reversa" "skipped_size_gate" "diff $LINES linhas fora de [$SIZE_MIN,$SIZE_MAX]"
else
  run_codex   "$CLAUDE_DIR/prompts/codex_adversarial.md"  "$WORK_DIR/codex.json"   "$DIFF_FILE" &
  PID_C=$!
  run_gemini  "$CLAUDE_DIR/prompts/gemini_adversarial.md" "$WORK_DIR/gemini.json"  "$DIFF_FILE" &
  PID_G=$!
  run_reversa "$DIFF_FILE"                                "$WORK_DIR/reversa.json" &
  PID_R=$!
fi
run_deepseek    "$CLAUDE_DIR/prompts/deepseek_adversarial.md"    "$WORK_DIR/deepseek.json"    "$DIFF_FILE" &
PID_D=$!
run_deepseek_qa "$CLAUDE_DIR/prompts/deepseek_qa_adversarial.md" "$WORK_DIR/deepseek-qa.json" "$DIFF_FILE" &
PID_Q=$!

# Watchdog: mata reviewers ainda vivos após WATCHDOG_SECS e sinaliza via marker.
WATCHDOG_FIRED="$WORK_DIR/.watchdog_fired"
_ALL_PIDS="$PID_C $PID_G $PID_D $PID_Q $PID_R"
(
  sleep "$WATCHDOG_SECS"
  _alive=0
  for _p in $_ALL_PIDS; do
    [[ -n "$_p" ]] && kill -0 "$_p" 2>/dev/null && _alive=1 && break
  done
  if [[ "$_alive" -eq 1 ]]; then
    touch "$WATCHDOG_FIRED" 2>/dev/null || true
    for _p in $_ALL_PIDS; do
      [[ -n "$_p" ]] && kill -9 "$_p" 2>/dev/null || true
    done
  fi
) &
WATCHDOG=$!
disown "$WATCHDOG" 2>/dev/null || true   # evita msg "Killed" do job control no stderr

for _p in $_ALL_PIDS; do
  [[ -n "$_p" ]] && wait "$_p" 2>/dev/null || true
done
kill -9 "$WATCHDOG" 2>/dev/null || true

# === Pós-watchdog: reviewers mortos no meio ficam com status "running" ===
if [[ -f "$WATCHDOG_FIRED" ]]; then
  for f in "$WORK_DIR/codex.json" "$WORK_DIR/gemini.json" "$WORK_DIR/deepseek.json" "$WORK_DIR/deepseek-qa.json" "$WORK_DIR/reversa.json"; do
    [[ -f "$f" ]] || continue
    st=$(jq -r '.reviewers_ran[0].status // "unknown"' "$f" 2>/dev/null | tr -d '\r' || echo "unknown")
    if [[ "$st" == "running" || "$st" == "unknown" ]]; then
      rv=$(jq -r '.reviewer // "unknown"' "$f" 2>/dev/null | tr -d '\r' || echo "unknown")
      printf '{"reviewer":"%s","findings":[],"reviewers_ran":[{"reviewer":"%s","status":"failed_timeout","reason":"morto pelo watchdog apos %ss"}]}' \
        "$rv" "$rv" "$WATCHDOG_SECS" > "$f"
    fi
  done
fi

# === Sanitiza: garante que cada arquivo é JSON válido ===
for rv in codex gemini deepseek deepseek-qa reversa; do
  f="$WORK_DIR/$rv.json"
  if [[ ! -s "$f" ]] || ! jq -e . "$f" >/dev/null 2>&1; then
    printf '{"reviewer":"%s","findings":[],"reviewers_ran":[{"reviewer":"%s","status":"failed_parse","reason":"arquivo ausente ou JSON invalido"}]}' \
      "$rv" "$rv" > "$f"
  fi
done

# === Agrega ===

# tr -d '\r': jq no Windows emite CRLF; sem isto o \r vaza pro reason/verdict.
VERDICT=$(jq -s -f "$SCRIPTS_DIR/aggregate.jq" \
  "$WORK_DIR/codex.json" "$WORK_DIR/gemini.json" "$WORK_DIR/deepseek.json" \
  "$WORK_DIR/deepseek-qa.json" "$WORK_DIR/reversa.json" 2>/dev/null | tr -d '\r')

if [[ -z "$VERDICT" ]] || ! echo "$VERDICT" | jq -e . >/dev/null 2>&1; then
  VERDICT='{"decision":"pass","summary":"agg_error: agregador falhou, fail-safe pass","reason":"","reviewers_ran":[],"all_findings":[]}'
fi

echo "$VERDICT" > "$LOG_DIR/verdict.json"
cp "$WORK_DIR"/*.json "$LOG_DIR/" 2>/dev/null || true
cp "$WORK_DIR"/*.err  "$LOG_DIR/" 2>/dev/null || true
cp "$WORK_DIR"/*.raw  "$LOG_DIR/" 2>/dev/null || true

# tr -d '\r' em toda captura: jq no Windows emite CRLF em CADA output.
DECISION=$(echo "$VERDICT" | jq -r '.decision // "pass"' 2>/dev/null | tr -d '\r' || echo "pass")
SUMMARY=$(echo  "$VERDICT" | jq -r '.summary // ""'      2>/dev/null | tr -d '\r' || echo "")
REASON=$(echo   "$VERDICT" | jq -r '.reason // ""'       2>/dev/null | tr -d '\r' || echo "")

# === Resposta ===

if [[ "$DECISION" == "block" ]]; then
  jq -n --arg s "$SUMMARY" --arg d "$REASON" '{
    decision: "block",
    reason: ("Adversarial review encontrou bloqueadores. " + $s + "\n\n" + $d
             + "\n\nComo agir:"
             + "\n- CORROBORADOS: 2+ reviewers concordam, alta confianca - resolva."
             + "\n- SOLO: so 1 reviewer viu, nao corroborado - VOCE adjudica: inspecione o codigo, "
             + "confirme se procede; se for falso positivo, explique e prossiga; se procede, resolva."
             + "\n- WARNINGS: avalie, nao bloqueiam sozinhos.")
  }' 2>/dev/null | tr -d '\r' || {
    # se até o jq -n falhar, não bloqueia
    echo "pass: jq -n falhou no bloco final" > "$LOG_DIR/passed.txt"
    exit 0
  }
  exit 2
fi

echo "pass: $SUMMARY" > "$LOG_DIR/passed.txt"
exit 0
