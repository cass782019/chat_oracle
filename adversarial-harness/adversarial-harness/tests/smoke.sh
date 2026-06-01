#!/usr/bin/env bash
# T4 - Smoke test E2E. Roda o orquestrador instalado contra um repo
# descartável com um bug plantado. Chamado pelo install.sh no final.
# Sucesso = exit 0/2 do orquestrador + verdict.json válido + degradação ok.
set -uo pipefail

CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"
ORCH="$CLAUDE_DIR/scripts/adversarial_review.sh"

fail() { echo "  [FALHOU] $*"; exit 1; }
pass() { echo "  [ok] $*"; }

[[ -f "$ORCH" ]] || fail "orquestrador não instalado em $ORCH"

TMP_DIR="$(mktemp -d 2>/dev/null || echo /tmp/adv_smoke_$$)"
mkdir -p "$TMP_DIR"
trap 'rm -rf "$TMP_DIR" 2>/dev/null || true' EXIT

cd "$TMP_DIR" || fail "não consegui entrar em $TMP_DIR"
git init -q 2>/dev/null || fail "git init falhou"
git config user.email smoke@test 2>/dev/null || true
git config user.name smoke 2>/dev/null || true

cat > app.py << 'EOF'
def divide(a, b):
    return a / b
EOF
git add . 2>/dev/null && git commit -q -m init 2>/dev/null || fail "commit inicial falhou"

touch .adversarial-review.yml

# bug plantado: muda contrato silenciosamente (exception -> None)
cat > app.py << 'EOF'
def divide(a, b):
    if b == 0:
        return None  # antes era exception; muda contrato silenciosamente
    return a / b
def helper_one(): pass
def helper_two(): pass
def helper_three(): pass
def helper_four(): pass
def helper_five(): pass
EOF

echo "  rodando orquestrador (pode levar até 180s se reviewers ativos)..."
CLAUDE_ADVERSARIAL_REVIEW=1 ADV_THROTTLE_SECS=0 bash "$ORCH" < /dev/null > /tmp/adv_smoke_out_$$ 2>/dev/null
RC=$?
echo "  exit code = $RC"

[[ "$RC" -eq 0 || "$RC" -eq 2 ]] || fail "exit code inesperado: $RC (esperado 0 ou 2)"
pass "exit code 0/2"

LATEST=$(ls -td "$CLAUDE_DIR"/logs/adversarial/*/ 2>/dev/null | head -1)
[[ -n "$LATEST" ]] || fail "nenhum log dir criado"

VERDICT="$LATEST/verdict.json"
SKIPPED="$LATEST/skipped.txt"

if [[ -f "$SKIPPED" ]]; then
  echo "  (orquestrador pulou: $(cat "$SKIPPED"))"
  # se pulou por gate legítimo ainda é sucesso de smoke — não travou
  pass "orquestrador terminou limpo (gate: skip)"
  rm -f /tmp/adv_smoke_out_$$
  echo "  SMOKE OK (degradação graciosa)"
  exit 0
fi

[[ -f "$VERDICT" ]] || fail "verdict.json não foi gerado"
jq -e . "$VERDICT" >/dev/null 2>&1 || fail "verdict.json não é JSON válido"
pass "verdict.json válido"

for k in decision summary reason all_findings; do
  jq -e "has(\"$k\")" "$VERDICT" >/dev/null 2>&1 || fail "verdict.json sem chave: $k"
done
pass "verdict.json tem todas as chaves"

DEC=$(jq -r '.decision' "$VERDICT")
[[ "$DEC" == "block" || "$DEC" == "pass" ]] || fail "decision inválida: $DEC"
pass "decision = $DEC"

echo "  --- reviewers_ran ---"
jq -r '.reviewers_ran[]? | "    \(.reviewer): \(.status) (\(.reason))"' "$VERDICT" 2>/dev/null \
  || echo "    (sem reviewers_ran)"

# pelo menos os 5 arquivos de reviewer existem e são JSON válido
for rv in codex gemini deepseek deepseek-qa reversa; do
  f="$LATEST/$rv.json"
  [[ -f "$f" ]] || fail "$rv.json ausente no log"
  jq -e . "$f" >/dev/null 2>&1 || fail "$rv.json não é JSON válido"
done
pass "todos os reviewer JSONs presentes e válidos (degradação graciosa confirmada)"

rm -f /tmp/adv_smoke_out_$$
echo "  SMOKE OK"
exit 0
