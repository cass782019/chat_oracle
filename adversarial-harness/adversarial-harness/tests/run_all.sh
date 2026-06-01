#!/usr/bin/env bash
# Suite de testes T1-T10 do harness adversarial.
# Não depende dos CLIs reais — usa stubs no PATH. Determinístico.
# Uso: bash tests/run_all.sh
set -uo pipefail

PKG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PAYLOAD="$PKG_DIR/payload"
PASS=0; FAIL=0
SANDBOX="$(mktemp -d 2>/dev/null || echo /tmp/adv_tests_$$)"
trap 'rm -rf "$SANDBOX" 2>/dev/null || true' EXIT

t_pass() { echo "  [PASS] $*"; PASS=$((PASS+1)); }
t_fail() { echo "  [FAIL] $*"; FAIL=$((FAIL+1)); }
hdr()    { echo; echo "### $* ###"; }

# Ambiente isolado por teste: HOME fake -> CLAUDE_DIR fake
fresh_home() {
  local h="$SANDBOX/home_$RANDOM$RANDOM"
  mkdir -p "$h/.claude/scripts/lib" "$h/.claude/prompts" \
           "$h/.claude/commands" "$h/.claude/logs/adversarial"
  cp "$PAYLOAD/scripts/adversarial_review.sh"   "$h/.claude/scripts/"
  cp "$PAYLOAD/scripts/aggregate.jq"            "$h/.claude/scripts/"
  cp "$PAYLOAD/scripts/lib/"*.sh                "$h/.claude/scripts/lib/"
  cp "$PAYLOAD/prompts/"*.md                    "$h/.claude/prompts/"
  chmod +x "$h/.claude/scripts/adversarial_review.sh" "$h/.claude/scripts/lib/"*.sh 2>/dev/null || true
  echo "$h"
}

# Cria um stub de CLI no PATH. $1=nome $2=corpo-do-script
make_stub() {
  local name="$1" body="$2" dir="$3"
  cat > "$dir/$name" << EOF
#!/usr/bin/env bash
$body
EOF
  chmod +x "$dir/$name"
}

# =====================================================================
hdr "T2 - Agregador isolado (aggregate.jq)"
AGG="$PAYLOAD/scripts/aggregate.jq"

# só block
r=$(echo '{"reviewer":"codex","findings":[{"severity":"block","file":"a","line":1,"category":"regression","rationale":"x"}]}
{"reviewer":"gemini","findings":[]}' | jq -s -f "$AGG" 2>/dev/null | jq -r '.decision')
[[ "$r" == "block" ]] && t_pass "block único -> block" || t_fail "block único -> $r"

# consenso: 2 warns mesma file/line/category
r=$(echo '{"reviewer":"codex","findings":[{"severity":"warn","file":"a","line":1,"category":"perf","rationale":"x"}]}
{"reviewer":"gemini","findings":[{"severity":"warn","file":"a","line":1,"category":"perf","rationale":"y"}]}' \
  | jq -s -f "$AGG" 2>/dev/null | jq -r '.decision')
[[ "$r" == "block" ]] && t_pass "consenso 2x warn -> block" || t_fail "consenso 2x warn -> $r"

# warn isolado -> pass
r=$(echo '{"reviewer":"codex","findings":[{"severity":"warn","file":"a","line":1,"category":"perf","rationale":"x"}]}
{"reviewer":"gemini","findings":[]}' | jq -s -f "$AGG" 2>/dev/null | jq -r '.decision')
[[ "$r" == "pass" ]] && t_pass "warn isolado -> pass" || t_fail "warn isolado -> $r"

# todos vazios -> pass
r=$(echo '{"reviewer":"codex","findings":[]}
{"reviewer":"gemini","findings":[]}' | jq -s -f "$AGG" 2>/dev/null | jq -r '.decision')
[[ "$r" == "pass" ]] && t_pass "todos vazios -> pass" || t_fail "todos vazios -> $r"

# reviewers_ran propagado
r=$(echo '{"reviewer":"codex","findings":[],"reviewers_ran":[{"reviewer":"codex","status":"ran","reason":"ok"}]}
{"reviewer":"gemini","findings":[],"reviewers_ran":[{"reviewer":"gemini","status":"failed_quota","reason":"x"}]}' \
  | jq -s -f "$AGG" 2>/dev/null | jq -r '.reviewers_ran | length')
[[ "$r" == "2" ]] && t_pass "reviewers_ran propagado (2)" || t_fail "reviewers_ran -> $r"

# =====================================================================
hdr "T3 - Gates do orquestrador"

# opt-in off -> exit 0, skip
H=$(fresh_home); REPO="$SANDBOX/repo_optout_$RANDOM"
mkdir -p "$REPO"; ( cd "$REPO" && git init -q && git config user.email a@b && git config user.name a \
  && echo "linha" > f.txt && git add . && git commit -q -m init ) 2>/dev/null
( cd "$REPO" && HOME="$H" bash "$H/.claude/scripts/adversarial_review.sh" < /dev/null ) >/dev/null 2>&1
rc=$?
[[ "$rc" -eq 0 ]] && t_pass "opt-in off -> exit 0" || t_fail "opt-in off -> exit $rc"

# diff trivial (< SIZE_MIN) -> soft-gate: codex/gemini/reversa pulam, deepseek roda
H=$(fresh_home); REPO="$SANDBOX/repo_small_$RANDOM"
mkdir -p "$REPO"; ( cd "$REPO" && git init -q && git config user.email a@b && git config user.name a \
  && echo "a" > f.txt && git add . && git commit -q -m init && echo "b" >> f.txt \
  && touch .adversarial-review.yml ) 2>/dev/null
out=$( cd "$REPO" && HOME="$H" CLAUDE_ADVERSARIAL_REVIEW=1 ADV_THROTTLE_SECS=0 \
  bash "$H/.claude/scripts/adversarial_review.sh" < /dev/null 2>&1; echo "rc=$?" )
rc="${out##*rc=}"
[[ "$rc" -eq 0 ]] && t_pass "diff trivial -> exit 0 (size gate soft)" || t_fail "diff trivial -> exit $rc"
latest=$(ls -td "$H"/.claude/logs/adversarial/*/ 2>/dev/null | head -1)
[[ -f "$latest/size_gate.txt" ]] && t_pass "diff trivial gerou size_gate.txt" || t_fail "sem size_gate.txt"
# codex deve aparecer como skipped_size_gate no verdict; deepseek NÃO deve estar nessa lista
if [[ -f "$latest/verdict.json" ]] && command -v jq >/dev/null 2>&1; then
  codex_st=$(jq -r '.reviewers_ran[]? | select(.reviewer=="codex") | .status' "$latest/verdict.json" 2>/dev/null)
  [[ "$codex_st" == "skipped_size_gate" ]] && t_pass "codex marcado skipped_size_gate" \
    || t_fail "codex status='$codex_st' (esperado skipped_size_gate)"
fi

# não-repo -> exit 0
H=$(fresh_home); NOREPO="$SANDBOX/norepo_$RANDOM"; mkdir -p "$NOREPO"
( cd "$NOREPO" && HOME="$H" CLAUDE_ADVERSARIAL_REVIEW=1 \
  bash "$H/.claude/scripts/adversarial_review.sh" < /dev/null ) >/dev/null 2>&1
rc=$?
[[ "$rc" -eq 0 ]] && t_pass "não-repo -> exit 0" || t_fail "não-repo -> exit $rc"

# =====================================================================
hdr "T1/T5 - Runners com stub + degradação graciosa"

STUBDIR="$SANDBOX/stubs"; mkdir -p "$STUBDIR"
# diff compartilhado pros testes de runner (run_codex/gemini agora exigem diff_file)
RT_DIFF="/tmp/rt_diff_$$.patch"
printf -- '--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-old\n+new\n' > "$RT_DIFF"

# stub codex que devolve JSON válido do schema (via -o last file)
make_stub codex '
out=""; while [[ $# -gt 0 ]]; do [[ "$1" == "-o" ]] && { out="$2"; shift; }; shift; done
echo "{\"reviewer\":\"codex\",\"findings\":[{\"severity\":\"warn\",\"file\":\"x.py\",\"line\":2,\"category\":\"contract\",\"rationale\":\"stub\"}]}" > "$out"
echo "{\"type\":\"event\"}"
exit 0' "$STUBDIR"

H=$(fresh_home)
( PATH="$STUBDIR:$PATH" HOME="$H" OPENAI_API_KEY=fake bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t1_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
if jq -e '.findings | length == 1' /tmp/codex_t1_$$.json >/dev/null 2>&1 \
   && [[ "$(jq -r '.reviewers_ran[0].status' /tmp/codex_t1_$$.json 2>/dev/null)" == "ran" ]]; then
  t_pass "T1 stub codex -> findings extraídos + status ran"
else
  t_fail "T1 stub codex -> $(cat /tmp/codex_t1_$$.json 2>/dev/null)"
fi
rm -f /tmp/codex_t1_$$.json

# T5: codex ausente do PATH -> skipped_no_cli, sem travar
H=$(fresh_home)
( PATH="/usr/bin:/bin" HOME="$H" bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t5_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/codex_t5_$$.json 2>/dev/null)
[[ "$st" == "skipped_no_cli" ]] && t_pass "T5 codex ausente -> skipped_no_cli" || t_fail "T5 -> $st"
jq -e '.findings == []' /tmp/codex_t5_$$.json >/dev/null 2>&1 \
  && t_pass "T5 codex ausente -> findings vazio (no-op)" || t_fail "T5 findings não-vazio"
rm -f /tmp/codex_t5_$$.json

# =====================================================================
hdr "T7 - Erros de API (retry / no-retry)"

# stub codex: erro transitório (429) sempre -> deve virar failed_api após retries
make_stub codex 'echo "Error: 429 rate limit exceeded" >&2; exit 1' "$STUBDIR"
H=$(fresh_home)
( PATH="$STUBDIR:$PATH" HOME="$H" OPENAI_API_KEY=fake \
  ADV_MAX_RETRIES=1 ADV_BACKOFF_BASE=0 bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t7a_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/codex_t7a_$$.json 2>/dev/null)
[[ "$st" == "failed_api" ]] && t_pass "T7 429 persistente -> failed_api" || t_fail "T7 429 -> $st"
rm -f /tmp/codex_t7a_$$.json

# stub codex: erro de auth (401) -> sem retry, failed_api
make_stub codex 'echo "Error: 401 unauthorized" >&2; exit 1' "$STUBDIR"
H=$(fresh_home)
( PATH="$STUBDIR:$PATH" HOME="$H" OPENAI_API_KEY=fake bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t7b_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/codex_t7b_$$.json 2>/dev/null)
rs=$(jq -r '.reviewers_ran[0].reason' /tmp/codex_t7b_$$.json 2>/dev/null)
[[ "$st" == "failed_api" && "$rs" == *"sem retry"* ]] \
  && t_pass "T7 401 -> failed_api sem retry" || t_fail "T7 401 -> $st / $rs"
rm -f /tmp/codex_t7b_$$.json

# =====================================================================
hdr "T8 - Quota esgotada + cooldown circuit-breaker"

make_stub codex 'echo "Error: insufficient_quota - you exceeded your current quota" >&2; exit 1' "$STUBDIR"
H=$(fresh_home)
CD_DIR="$H/.claude/logs/adversarial"
( PATH="$STUBDIR:$PATH" HOME="$H" OPENAI_API_KEY=fake ADV_COOLDOWN_DIR="$CD_DIR" bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t8a_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/codex_t8a_$$.json 2>/dev/null)
[[ "$st" == "failed_quota" ]] && t_pass "T8 quota -> failed_quota" || t_fail "T8 quota -> $st"
[[ -f "$CD_DIR/.cooldown_codex" ]] && t_pass "T8 marker de cooldown criado" || t_fail "T8 sem marker cooldown"

# segunda run dentro do cooldown -> skipped_quota_cooldown (mesmo com stub que daria erro)
( PATH="$STUBDIR:$PATH" HOME="$H" OPENAI_API_KEY=fake ADV_COOLDOWN_DIR="$CD_DIR" bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t8b_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/codex_t8b_$$.json 2>/dev/null)
[[ "$st" == "skipped_quota_cooldown" ]] && t_pass "T8 2ª run -> skipped_quota_cooldown" || t_fail "T8 2ª run -> $st"

# marker velho (>cooldown) -> volta a tentar
echo "1" > "$CD_DIR/.cooldown_codex"   # timestamp 1970 -> expirado
( PATH="$STUBDIR:$PATH" HOME="$H" OPENAI_API_KEY=fake ADV_COOLDOWN_DIR="$CD_DIR" bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_codex "$HOME/.claude/prompts/codex_adversarial.md" /tmp/codex_t8c_'$$'.json /tmp/rt_diff_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/codex_t8c_$$.json 2>/dev/null)
[[ "$st" == "failed_quota" ]] && t_pass "T8 marker expirado -> volta a tentar" || t_fail "T8 expirado -> $st"
rm -f /tmp/codex_t8a_$$.json /tmp/codex_t8b_$$.json /tmp/codex_t8c_$$.json

# =====================================================================
hdr "T6 - Falso positivo (diff inofensivo nao deve bloquear)"
# stub codex+gemini que dizem "vazio" -> decision deve ser pass
make_stub codex '
out=""; while [[ $# -gt 0 ]]; do [[ "$1" == "-o" ]] && { out="$2"; shift; }; shift; done
echo "{\"reviewer\":\"codex\",\"findings\":[]}" > "$out"; echo "{}"; exit 0' "$STUBDIR"
make_stub gemini '
echo "{\"response\":\"{\\\"reviewer\\\":\\\"gemini\\\",\\\"findings\\\":[]}\"}"; exit 0' "$STUBDIR"
H=$(fresh_home); REPO="$SANDBOX/repo_fp_$RANDOM"
mkdir -p "$REPO"
( cd "$REPO" && git init -q && git config user.email a@b && git config user.name a \
  && printf 'a\nb\nc\nd\ne\nf\ng\nh\ni\nj\nk\nl\n' > f.txt && git add . && git commit -q -m init \
  && printf 'a\nb\nc\nd\ne\nf\ng\nh\ni\nj\nk\nl\nm\nn\no\n' > f.txt \
  && touch .adversarial-review.yml ) 2>/dev/null
out=$( cd "$REPO" && PATH="$STUBDIR:$PATH" HOME="$H" CLAUDE_ADVERSARIAL_REVIEW=1 \
  OPENAI_API_KEY=fake GOOGLE_API_KEY=fake ADV_THROTTLE_SECS=0 ADV_WATCHDOG_SECS=20 \
  bash "$H/.claude/scripts/adversarial_review.sh" < /dev/null 2>&1; echo "rc=$?" )
rc="${out##*rc=}"
latest=$(ls -td "$H"/.claude/logs/adversarial/*/ 2>/dev/null | head -1)
dec=$(jq -r '.decision' "$latest/verdict.json" 2>/dev/null)
[[ "$rc" -eq 0 && "$dec" == "pass" ]] \
  && t_pass "T6 diff inofensivo -> exit 0 + decision pass" \
  || t_fail "T6 -> exit $rc decision=$dec"

# =====================================================================
hdr "T11 - run_deepseek (stub de API, sem rede)"

# stub curl: simula a API DeepSeek devolvendo content com JSON do schema.
make_stub curl '
out=""; prev=""
for a in "$@"; do [[ "$prev" == "-o" ]] && out="$a"; prev="$a"; done
# escreve resposta estilo OpenAI no arquivo -o e ecoa o http_code (200)
cat > "$out" << "JSON"
{"choices":[{"message":{"content":"{\"reviewer\":\"deepseek\",\"findings\":[{\"severity\":\"warn\",\"file\":\"x.py\",\"line\":3,\"category\":\"contract\",\"rationale\":\"stub\"}]}"}}]}
JSON
printf "200"
exit 0' "$STUBDIR"
H=$(fresh_home)
printf -- "--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-old\n+new\n" > /tmp/ds_t11_$$.patch
( PATH="$STUBDIR:$PATH" HOME="$H" DEEPSEEK_API_KEY=fake bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_deepseek "$HOME/.claude/prompts/deepseek_adversarial.md" /tmp/ds_t11_'$$'.json /tmp/ds_t11_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/ds_t11_$$.json 2>/dev/null)
nf=$(jq -r '.findings | length' /tmp/ds_t11_$$.json 2>/dev/null)
[[ "$st" == "ran" && "$nf" == "1" ]] \
  && t_pass "T11 stub deepseek -> ran + 1 finding extraído" \
  || t_fail "T11 deepseek -> status=$st findings=$nf"

# sem key e sem config.yaml -> skipped_no_auth
H=$(fresh_home)
( PATH="$STUBDIR:$PATH" HOME="$H" bash -c '
  unset DEEPSEEK_API_KEY
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_deepseek "$HOME/.claude/prompts/deepseek_adversarial.md" /tmp/ds_t11b_'$$'.json /tmp/ds_t11_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/ds_t11b_$$.json 2>/dev/null)
[[ "$st" == "skipped_no_auth" ]] && t_pass "T11 deepseek sem key -> skipped_no_auth" || t_fail "T11 sem key -> $st"

# HTTP 402 (quota) -> failed_quota + cooldown
make_stub curl '
out=""; prev=""
for a in "$@"; do [[ "$prev" == "-o" ]] && out="$a"; prev="$a"; done
echo "{\"error\":{\"message\":\"insufficient_quota\"}}" > "$out"
printf "402"
exit 0' "$STUBDIR"
H=$(fresh_home); CD_DIR="$H/.claude/logs/adversarial"
( PATH="$STUBDIR:$PATH" HOME="$H" DEEPSEEK_API_KEY=fake ADV_COOLDOWN_DIR="$CD_DIR" bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_deepseek "$HOME/.claude/prompts/deepseek_adversarial.md" /tmp/ds_t11c_'$$'.json /tmp/ds_t11_'$$'.patch
' ) 2>/dev/null
st=$(jq -r '.reviewers_ran[0].status' /tmp/ds_t11c_$$.json 2>/dev/null)
[[ "$st" == "failed_quota" ]] && t_pass "T11 deepseek HTTP 402 -> failed_quota" || t_fail "T11 402 -> $st"
[[ -f "$CD_DIR/.cooldown_deepseek" ]] && t_pass "T11 deepseek cooldown marker criado" || t_fail "T11 sem cooldown marker"
rm -f /tmp/ds_t11_$$.json /tmp/ds_t11b_$$.json /tmp/ds_t11c_$$.json /tmp/ds_t11_$$.patch

# =====================================================================
hdr "T12 - run_deepseek_qa (QA reviewer, stub de API)"

# stub curl: devolve content QA com reviewer "deepseek-qa" e categoria test_gap
make_stub curl '
out=""; prev=""
for a in "$@"; do [[ "$prev" == "-o" ]] && out="$a"; prev="$a"; done
cat > "$out" << "JSON"
{"choices":[{"message":{"content":"{\"reviewer\":\"deepseek-qa\",\"findings\":[{\"severity\":\"warn\",\"file\":\"x.py\",\"line\":2,\"category\":\"test_gap\",\"rationale\":\"mudanca de logica sem teste\"}]}"}}]}
JSON
printf "200"
exit 0' "$STUBDIR"
H=$(fresh_home)
printf -- "--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-old\n+new\n" > /tmp/ds_t12_$$.patch
( PATH="$STUBDIR:$PATH" HOME="$H" DEEPSEEK_API_KEY=fake bash -c '
  source "$HOME/.claude/scripts/lib/reviewer_runners.sh"
  run_deepseek_qa "$HOME/.claude/prompts/deepseek_qa_adversarial.md" /tmp/ds_t12_'$$'.json /tmp/ds_t12_'$$'.patch
' ) 2>/dev/null
rv=$(jq -r '.reviewer' /tmp/ds_t12_$$.json 2>/dev/null)
st=$(jq -r '.reviewers_ran[0].status' /tmp/ds_t12_$$.json 2>/dev/null)
cat=$(jq -r '.findings[0].category' /tmp/ds_t12_$$.json 2>/dev/null)
[[ "$rv" == "deepseek-qa" && "$st" == "ran" ]] \
  && t_pass "T12 run_deepseek_qa -> reviewer=deepseek-qa + status ran" \
  || t_fail "T12 qa -> reviewer=$rv status=$st"
[[ "$cat" == "test_gap" ]] && t_pass "T12 QA finding categoria test_gap" || t_fail "T12 categoria -> $cat"

# QA e review usam cooldown SEPARADO (chaves de reviewer distintas)
rm -f /tmp/ds_t12_$$.json /tmp/ds_t12_$$.patch
rm -f "$STUBDIR/curl"

# =====================================================================
hdr "T10 - Installer idempotente"
H=$(mktemp -d 2>/dev/null || echo /tmp/adv_t10_$$)
mkdir -p "$H"
echo '{"model":"opus","voice":{"enabled":true}}' > "$H/settings_seed.json"
mkdir -p "$H/.claude"; cp "$H/settings_seed.json" "$H/.claude/settings.json"
# roda installer 2x
HOME="$H" CLAUDE_DIR="$H/.claude" bash "$PKG_DIR/install.sh" --no-smoke >/dev/null 2>&1
rc1=$?
HOME="$H" CLAUDE_DIR="$H/.claude" bash "$PKG_DIR/install.sh" --no-smoke >/dev/null 2>&1
rc2=$?
n_hooks=$(jq '[.hooks.Stop[]?.hooks[]? | select(.command | contains("adversarial_review.sh"))] | length' \
  "$H/.claude/settings.json" 2>/dev/null)
keep_model=$(jq -r '.model' "$H/.claude/settings.json" 2>/dev/null)
keep_voice=$(jq -r '.voice.enabled' "$H/.claude/settings.json" 2>/dev/null)
[[ "$rc1" -eq 0 && "$rc2" -eq 0 ]] && t_pass "T10 installer roda 2x sem erro" || t_fail "T10 rc1=$rc1 rc2=$rc2"
[[ "$n_hooks" == "1" ]] && t_pass "T10 hook não duplica (n=1)" || t_fail "T10 hook duplicou (n=$n_hooks)"
[[ "$keep_model" == "opus" && "$keep_voice" == "true" ]] \
  && t_pass "T10 chaves pré-existentes preservadas" || t_fail "T10 perdeu chaves (model=$keep_model voice=$keep_voice)"
rm -rf "$H" 2>/dev/null || true

# =====================================================================
echo
echo "====================================="
echo "  RESULTADO: $PASS passou, $FAIL falhou"
echo "====================================="
[[ "$FAIL" -eq 0 ]] && exit 0 || exit 1
