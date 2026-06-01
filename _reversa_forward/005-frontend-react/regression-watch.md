# Regression Watch — 005-frontend-react

> Gerado por reversa-coding em 2026-06-01.
> Verificado por `/reversa` (re-extração) em execuções futuras.

## Watch items (peso de regressão — regras 🟢)

> Feature aditiva. Itens cobrem invariantes 🟢 dos novos componentes (api +
> frontend) e a mudança de estado que a re-extração deve refletir.

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|----|--------------------------|------------------------------|---------------------|-------------------|
| W023 | `_reversa_sdd/architecture.md` + `backend/api/`, `frontend/` | O projeto passa a TER uma API HTTP do chat e um frontend React; re-extração deve refleti-los | presença | Re-extração ignora api/frontend |
| W024 | `backend/api/debate_service.py` | run_debate roda em thread com conexão SQLite própria (não compartilha conexão entre threads) | presença | Conexão SQLite compartilhada entre threads; erro de thread |
| W025 | `backend/api/sinks.py` + `debate_service.py` | SSE transmite E persiste no mesmo fluxo (QueueSink + SqliteSink via FanoutSink) | presença | Stream sem persistir, ou persistir sem transmitir |
| W026 | `backend/api/app.py` | CORS restrito à origem do front (localhost:5173); credenciais nunca no cliente (RN-08) | presença | CORS aberto a `*` ou segredo exposto ao browser |
| W027 | `backend/api/app.py` + `frontend/src/api.ts` | Contrato `GET /debate/stream` (SSE), `GET /debate/{id}`, `GET /conversas` estável | redação | Mudança de rota/forma quebra o front |

## Observações (regras 🟡 / 🔴 — sem peso de regressão)

- 🟡 EventSource é GET-only → o stream é GET; mudar para POST exige fetch-stream.
- 🟡 Modos Pesquisa Qualitativa e Experimento ficam no roadmap (só Engenharia no MVP).
- 🔴 RN-14 (tokens=0): persistido como vier; medição real virá com export-metricas.

## Histórico de re-extrações

### Re-extração 2026-06-01

| ID | Veredito | Observação |
|----|----------|------------|
| W023 | 🟢 verde | `architecture.md#10` atualizado: projeto AGORA tem API HTTP do chat + frontend React |
| W024 | 🟢 verde | run_debate em thread com conexão SQLite própria (`debate_service.py`; test_api verde) |
| W025 | 🟢 verde | SSE transmite E persiste (QueueSink+SqliteSink via FanoutSink; test_stream verde) |
| W026 | 🟢 verde | CORS restrito a localhost:5173; credenciais nunca no cliente (`app.py`) |
| W027 | 🟢 verde | Contrato `/debate/stream`, `/debate/{id}`, `/conversas` estável (test_api verde) |

## Arquivadas

_(vazio)_
