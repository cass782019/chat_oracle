# Chat Oracle

Plataforma de **debate adversarial multi-IA**: você faz uma pergunta e quatro IAs
de fornecedores diferentes (Claude, DeepSeek, Gemini, Codex) debatem em rodadas —
propõem, criticam e refutam umas às outras — até um juiz-LLM declarar consenso ou
o limite de rodadas. O resultado é um **veredito agregado**, transmitido ao vivo,
com **transparência total de participação** (quem respondeu, quem ficou ausente e
por quê) e persistência em SQLite.

> Construído com engenharia reversa + spec-driven development (framework Reversa):
> ideação → personas → PRD → 9 specs SDD → ciclo forward por feature.

## Arquitetura

```
React (SSE) → FastAPI /debate/stream → orquestrador de debate
   → gateway de IAs (4 vozes) → veredito agregado (juiz-LLM)
   → persistência SQLite (transmite e grava no mesmo fluxo)
```

| Camada | Tecnologia | Pasta |
|--------|-----------|-------|
| Frontend | Vite + React + TypeScript (3 modos: Engenharia / Pesquisa / Experimento) | `frontend/` |
| API | FastAPI + SSE | `backend/api/` |
| Orquestração | Python (rodadas, papéis, juiz, degradação graciosa) | `backend/orquestrador_debate/` |
| Vozes | Claude (proxyclaude), DeepSeek (API), Gemini/Codex (CLI) | `backend/gateway_ias/` |
| Memória | SQLite (6 tabelas) | `backend/memoria_sqlite/` |
| Segredos | env → `~/.claude/.adversarial.env` (fora do repo) | `backend/secrets_config/` |

Ativos reutilizados: **`proxyclaude/`** (proxy local da assinatura Claude Pro/Max)
e **`adversarial-harness/`** (blueprint do protocolo adversarial).

## Como rodar

**Backend (API):**
```bash
cd backend
pip install fastapi uvicorn requests
uvicorn api.app:app --port 9000          # Swagger em /docs
```

**Frontend:**
```bash
cd frontend
npm install
# aponte o front para a API:
VITE_API_BASE=http://localhost:9000 npm run dev   # http://localhost:5173
```

**Credenciais (fora do repositório):** coloque as chaves em
`~/.claude/.adversarial.env` (ex.: `DEEPSEEK_API_KEY=...`). O Claude usa o
`proxyclaude` (assinatura Pro/Max); Gemini/Codex usam os CLIs autenticados.

## Testes

```bash
cd backend && python -m unittest discover -s tests -p "test_*.py"
```

## Status

MVP funcional (vertical slice completo, testado). **Roadmap:** grounding/busca web
auditável, integração com artigos científicos, compressão de tokens (caveman),
métricas/benchmark em lote e os 3 modos de UI completos.
