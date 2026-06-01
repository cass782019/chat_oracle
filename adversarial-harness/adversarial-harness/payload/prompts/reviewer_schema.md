# Schema de saída obrigatório (todos os reviewers)

Todo reviewer DEVE retornar EXCLUSIVAMENTE JSON neste schema, sem markdown, sem prosa, sem code fences:

{
  "reviewer": "codex" | "gemini" | "deepseek" | "deepseek-qa" | "reversa",
  "findings": [
    {
      "severity": "block" | "warn" | "info",
      "file": "<caminho relativo ao repo>",
      "line": <int ou null>,
      "category": "regression" | "contract" | "security" | "perf" | "concurrency" | "spec_violation" | "cross_file_impact" | "test_gap" | "other",
      "rationale": "<1-3 frases, máximo 280 chars>"
    }
  ]
}

REGRAS DE SEVERIDADE:
- "block": bug claro, regressão, contrato quebrado, falha de segurança, violação de spec. NÃO usar para opinião ou estilo.
- "warn": vale revisão humana mas evidência não é conclusiva. Smells, dúvidas legítimas.
- "info": observação informativa. Use com parcimônia.

Se nada encontrado: {"reviewer": "<nome>", "findings": []}.
