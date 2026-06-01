# Input: array com os JSONs dos reviewers (jq -s)
# Output: {decision, summary, reason, reviewers_ran, all_findings}
#
# Política de confiança:
#   consensus  -> 2+ reviewers no mesmo (file,line,category) -> alta confiança
#   solo       -> 1 reviewer só -> uncorroborado, Claude Code deve adjudicar
# Um "block" solo ainda bloqueia (default seguro: não derruba achado real),
# mas o reason marca [SOLO] pra Claude verificar em vez de obedecer cego.

def collect:
  [ .[] | (.reviewer // "unknown") as $r
        | (.findings // [])[]
        | . + {source: $r} ];

# anota cada finding com confidence: "consensus" | "solo"
def annotate(findings):
  ( findings
    | group_by([.file, .line, .category])
    | map( . as $g
           | ($g | length) as $n
           | $g | map(. + {confidence: (if $n >= 2 then "consensus" else "solo" end)}) )
    | add ) // [];

def decide(findings):
  (findings | map(select(.severity == "block")) | length) as $blocks
  | (findings
      | group_by([.file, .line, .category])
      | map(select(length >= 2 and (map(.severity) | any(. == "warn" or . == "block"))))
      | length) as $consensus
  | if $blocks > 0 then "block"
    elif $consensus > 0 then "block"
    else "pass" end;

. as $reviews
| collect as $raw
| annotate($raw) as $all
| decide($all) as $dec
| ($all | map(select(.severity=="block")) | length) as $nb
| ($all | map(select(.severity=="warn"))  | length) as $nw
| ($all | map(select(.severity=="info"))  | length) as $ni
| ($all | map(select(.severity=="block" and .confidence=="consensus")) | length) as $nb_cons
| ($all | map(select(.severity=="block" and .confidence=="solo"))      | length) as $nb_solo
| ($reviews | map(.reviewers_ran // empty) | add // []) as $ran
| ($ran | map(select(.status == "ran")) | length) as $n_ran
| ($ran | length) as $n_total
# blocos do reason, separados por confiança
| ($all
   | map(select(.severity=="block" and .confidence=="consensus"))
   | map("[CONSENSO block] \(.file):\(.line // "?") (\(.category)) - \(.rationale) [fontes: \(.source)]")) as $r_cons
| ($all
   | map(select(.severity=="block" and .confidence=="solo"))
   | map("[SOLO block - ADJUDIQUE: so \(.source) viu, nao corroborado] \(.file):\(.line // "?") (\(.category)) - \(.rationale)")) as $r_solo
| ($all
   | map(select(.severity=="warn"))
   | group_by([.file, .line, .category])
   | map( . as $g | ($g|length) as $n
          | ($g[0]) as $f
          | (if $n >= 2 then "[CONSENSO warn]" else "[SOLO warn]" end)
            + " \($f.file):\($f.line // "?") (\($f.category)) - "
            + ($g | map(.rationale) | join(" || "))
            + " [fontes: \($g | map(.source) | unique | join(","))]" )) as $r_warn
| {
    decision: $dec,
    summary: (
      "\($all | length) achados (\($nb) block[\($nb_cons) consenso/\($nb_solo) solo], \($nw) warn, \($ni) info)"
      + (if $n_total > 0 then " | reviewers: \($n_ran)/\($n_total) ativos" else "" end)
      + (if $n_ran == 0 and $n_total > 0 then " | ATENCAO: nenhum reviewer rodou" else "" end)
      + (if $nb_solo > 0 then " | CONFLITO: \($nb_solo) block solo p/ adjudicar" else "" end)
    ),
    reason: (
      ( (if ($r_cons | length) > 0
         then ["== BLOQUEADORES CORROBORADOS (alta confianca) =="] + $r_cons else [] end)
      + (if ($r_solo | length) > 0
         then ["", "== BLOQUEADORES SOLO (1 reviewer so - VERIFIQUE antes de aceitar/rejeitar) =="] + $r_solo else [] end)
      + (if ($r_warn | length) > 0
         then ["", "== WARNINGS =="] + $r_warn else [] end)
      ) | join("\n")
    ),
    reviewers_ran: $ran,
    all_findings: $all
  }
