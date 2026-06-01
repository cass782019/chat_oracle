# Inventário — chat_oracle (extração reversa do código existente)

> Gerado por reversa-scout em 2026-06-01.
> Escopo: código real do repositório (`proxyclaude/`, `adversarial-harness/`).
> Não inclui os artefatos forward do Chat Oracle (ainda não implementados).

## 1. Visão geral

| Métrica | Valor |
|---------|-------|
| Linguagem principal | Python (proxyclaude) + Bash (adversarial-harness) |
| Frameworks | FastAPI, uvicorn, claude-agent-sdk (Python); jq (harness) |
| Módulos top-level | 2 (`proxyclaude`, `adversarial-harness`) |
| Banco de dados | Ausente |
| Integrações externas | Claude Code CLI (OAuth Pro/Max), API DeepSeek, Codex CLI, Gemini CLI |

## 2. Estrutura de pastas (filtrada)

```
proxyclaude/                      # proxy FastAPI OpenAI-compat sobre Claude Pro/Max
├── server.py                     # app FastAPI, endpoints, streaming SSE (380 linhas)
├── webui.py                      # UI web (609 linhas)
├── example_client.py             # exemplos de uso do proxy
├── test_proxy.py                 # testes do proxy
├── diag_chars.py / diag_file.py / diag_real.py / diag_sdk.py   # diagnósticos F009
├── requirements.txt              # deps Python
├── setup.bat / setup.sh / start.bat / start.sh                 # bootstrap
└── README.md

adversarial-harness/adversarial-harness/   # orquestrador de revisão adversarial multi-agente
├── install.sh / install.ps1      # installer portátil (idempotente)
├── lib/detect.sh                 # detecção de OS/pkg-manager
├── payload/                      # deployado para ~/.claude/
│   ├── scripts/
│   │   ├── adversarial_review.sh # orquestrador (Stop hook), 220 linhas
│   │   ├── aggregate.jq          # política de severidade/consenso, 81 linhas
│   │   └── lib/                  # opt_in_check, reviewer_runners, locate_tools
│   ├── prompts/                  # codex, gemini, deepseek, deepseek_qa, schema
│   └── commands/adversarial-review.md
├── tests/run_all.sh / smoke.sh
└── README.md
```

## 3. Pontos de entrada

| Tipo | Arquivo | Observação |
|------|---------|------------|
| App HTTP | `proxyclaude/server.py` (`__main__`) | uvicorn em `0.0.0.0:8000` (env `PORT`) |
| UI | `proxyclaude/webui.py` | interface web |
| Bootstrap | `proxyclaude/start.bat` / `start.sh` | inicia o servidor |
| Orquestrador | `adversarial-harness/.../payload/scripts/adversarial_review.sh` | Stop hook do Claude Code |
| Installer | `adversarial-harness/.../install.sh` (+ `.ps1`) | deploy para `~/.claude/` |

## 4. Endpoints HTTP (proxyclaude, OpenAI-compatible)

| Método | Rota | Função |
|--------|------|--------|
| GET | `/` | info do servidor |
| GET | `/health` | health check |
| GET | `/v1/models` | lista modelos disponíveis |
| POST | `/v1/chat/completions` | chat completions (single-shot e `stream=true` via SSE) |
| GET | `/docs` | Swagger (FastAPI) |

Modelos: `claude-opus-4-6` (default), `claude-sonnet-4-6`, `claude-haiku-4-5-20251001`.

## 5. Banco de dados

Ausente. Nenhum DDL, migration ou ORM. (O Chat Oracle introduzirá SQLite no
componente `memoria-sqlite`, ainda não implementado.)

## 6. Testes

| Projeto | Arquivos | Framework |
|---------|----------|-----------|
| proxyclaude | `test_proxy.py` | script de teste próprio |
| adversarial-harness | `tests/run_all.sh` (T1-T10), `tests/smoke.sh` | bash com stubs, determinístico |

## 7. Módulos para a fase de Escavação (Arqueólogo)

1. **proxyclaude** — proxy FastAPI OpenAI-compat sobre `claude-agent-sdk`.
2. **adversarial-harness** — orquestrador bash de revisão adversarial multi-agente.

---

## 8. Re-extração 2026-06-01 — Chat Oracle implementado 🟢

O projeto deixou de ter só os dois ativos legados. Agora existe o **código do
Chat Oracle** (features 001-005 do ciclo forward), em Python + React/TS:

**`backend/` (Python):**
| Módulo | Papel | Arquivos |
|--------|-------|----------|
| `secrets_config` | Resolução segura de segredos (env → `.adversarial.env`), mascaramento | 6 .py |
| `gateway_ias` | Interface única das 4 vozes (Claude/proxyclaude, DeepSeek, Gemini, Codex) | 8 .py |
| `orquestrador_debate` | Debate em rodadas, papéis, juiz-LLM, EventSink | 6 .py |
| `memoria_sqlite` | Persistência SQLite (6 tabelas) + SqliteSink | 4 .py + `schema.sql` |
| `api` | FastAPI: `GET /debate/stream` (SSE), `GET /debate/{id}`, `GET /conversas` | 5 .py |
| `tests` | 24 testes (unittest), todos verdes | 5 `test_*.py` |

**`frontend/` (Vite + React + TypeScript):** App Modo Engenharia — `App.tsx`,
`api.ts`, `types.ts`, hook `useDebateSSE`, componentes `PerguntaForm`,
`DebateAoVivo`, `Veredito`, `RodapeParticipacao`, `Historico`. `vite build` OK.

**Banco de dados:** **PRESENTE** (antes ausente) — SQLite em
`backend/memoria_sqlite/schema.sql`: tabelas `conversa, debate, evento, fonte,
participacao, veredito` com FKs `ON DELETE CASCADE`.

**Entry points novos:** `backend/api/app.py` (uvicorn `:8100`), `frontend` (Vite `:5173`).
