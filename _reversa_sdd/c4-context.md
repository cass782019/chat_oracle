# C4 — Contexto (Nível 1) — chat_oracle

> Gerado por reversa-architect em 2026-06-01.

```mermaid
C4Context
    title Contexto — chat_oracle (estado atual: proxyclaude + adversarial-harness)

    Person(dev, "Desenvolvedor / Power user", "Usa IA para tarefas e revisão de código")

    System(proxy, "proxyclaude", "Proxy FastAPI OpenAI-compat (localhost:8000)")
    System(harness, "adversarial-harness", "Revisão adversarial multi-agente (Stop hook do Claude Code)")

    System_Ext(claudecli, "Claude Code CLI", "OAuth Claude.ai Pro/Max")
    System_Ext(deepseek, "API DeepSeek", "deepseek-chat (REST)")
    System_Ext(codex, "Codex CLI", "Reviewer de regressão local")
    System_Ext(gemini, "Gemini CLI", "Reviewer cross-file (janela longa)")

    Rel(dev, proxy, "POST /v1/chat/completions", "HTTP/JSON, OpenAI-compat")
    Rel(proxy, claudecli, "query() via claude-agent-sdk", "subprocess + OAuth")
    Rel(dev, harness, "fim de cada turno", "Stop hook")
    Rel(harness, deepseek, "revisa o diff inline", "HTTPS REST")
    Rel(harness, codex, "revisa o diff", "subprocess")
    Rel(harness, gemini, "revisa o diff", "subprocess")
```

## Fronteiras

- **Dentro do sistema:** proxyclaude (Python/FastAPI) e adversarial-harness (Bash/jq).
- **Atores:** um único usuário local (single-user, sem RBAC).
- **Sistemas externos:** Claude Code CLI (autenticação Pro/Max), API DeepSeek,
  Codex CLI, Gemini CLI.
- **Protocolos:** HTTP/JSON (OpenAI-compat) no proxy; subprocess e REST no harness.
