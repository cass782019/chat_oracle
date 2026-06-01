# Roadmap: frontend-react — interface + API do Chat Oracle

> Identificador: `005-frontend-react`
> Data: `2026-06-01`
> Requirements: `_reversa_forward/005-frontend-react/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Duas partes que fecham o vertical slice ponta a ponta:

**(A) API FastAPI** (`backend/api/`): expõe o backend como HTTP. `POST /debate`
é um `text/event-stream` (SSE): um `QueueSink` (implementa `EventSink`) empurra
cada evento do `run_debate` para uma `queue.Queue`; um `FanoutSink` combina
`QueueSink` + `SqliteSink`, transmitindo **e** persistindo ao mesmo tempo. O
`debate_service` cria a conversa/debate no `memoria-sqlite`, roda `run_debate`
numa thread com o `FanoutSink`, e o gerador SSE drena a fila até um sentinela,
salvando participação e veredito no fim. `GET /debate/{id}` e `GET /conversas`
leem do `memoria-sqlite`. Reusa as features 001-004.

**(B) Frontend Vite+React+TypeScript** (`frontend/`): `PerguntaForm` (config de
vozes/rodadas) → `useDebateSSE` (hook que abre `EventSource` para `POST /debate`)
→ `DebateAoVivo` (agrupa eventos por rodada) → `Veredito` + `RodapeParticipacao`.
`Historico` consome `GET /conversas` e `GET /debate/{id}`. Modo Engenharia só.

## 2. Princípios aplicados

> `.reversa/principles.md` ausente — sem princípios formais.

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| n/a | — | n/a |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | API FastAPI em `backend/api/` | Decisão do usuário; reusa padrão do proxyclaude | sub-feature separada; mocks | 🟢 |
| D-02 | `POST /debate` como SSE (`text/event-stream`) | Decisão do usuário; debate ao vivo | polling; single-shot | 🟢 |
| D-03 | `QueueSink` (EventSink) + `FanoutSink` (Queue+Sqlite) | Transmite e persiste com o mesmo fluxo de eventos | duplicar lógica | 🟢 |
| D-04 | `run_debate` numa thread; SSE drena `queue.Queue` até sentinela | run_debate é síncrono; thread não bloqueia o event loop (lição RN-13 do proxyclaude) | rodar no loop | 🟢 |
| D-05 | Vite + React + TypeScript | Decisão do usuário | CRA; Next; JS | 🟢 |
| D-06 | `EventSource` nativo no front para o SSE | Padrão do browser para SSE | websocket; fetch-stream | 🟡 |
| D-07 | CORS restrito à origem do dev server (localhost:5173) | Segurança; o proxyclaude usa `*`, aqui restringimos | CORS `*` | 🟡 |
| D-08 | Modelos Pydantic para request/response da API | Validação e doc automática (Swagger) | dict cru | 🟢 |
| D-09 | Caminho do banco e URL da API por env/config | Testabilidade e flexibilidade | hardcode | 🟡 |

## 4. Premissas

> Nenhuma premissa de `[DÚVIDA]` — requirements fechado.

| Premissa | Origem | Risco se errada |
|----------|--------|-----------------|
| n/a | — | — |

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| api (novo) | `_reversa_sdd/sdd/frontend-react.md` | componente-novo | FastAPI: SSE + REST sobre o backend |
| frontend (novo) | `_reversa_sdd/sdd/frontend-react.md` | componente-novo | React/TS Modo Engenharia |
| orquestrador-debate | `backend/orquestrador_debate/` | contrato-consumido | `run_debate` + `EventSink` (QueueSink) |
| memoria-sqlite | `backend/memoria_sqlite/` | contrato-consumido | criar/carregar/listar + `SqliteSink` |
| proxyclaude | `_reversa_sdd/code-analysis.md#1` | espelha-padrão | FastAPI + SSE como referência |

## 6. Delta no modelo de dados

- Resumo: **sem novas tabelas**. A API usa o esquema da feature 004. Acrescenta
  apenas DTOs de transporte (Pydantic) request/response, em memória.
- Detalhe em: `_reversa_forward/005-frontend-react/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| Chat Oracle Debate API | HTTP (SSE + REST) — **produzido** | `_reversa_forward/005-frontend-react/interfaces/debate-api.md` |

## 8. Plano de migração

n/a — componentes novos. Operacional: subir a API (`uvicorn`) e o dev server do
Vite. A API reusa o banco da feature 004 (criado on-demand).

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| SSE + thread + SQLite (conexão por thread) | alto | médio | Cada debate abre sua conexão SQLite na thread; não compartilhar conexão entre threads (regra do sqlite3) |
| Event loop travar com run_debate síncrono | médio | médio | Rodar em thread (D-04), espelhando a lição do proxyclaude (RN-13) |
| Front e API em portas distintas (CORS) | médio | alto (dev) | CORS explícito para localhost:5173 (D-07) |
| Vozes reais offline no demo | baixo | alto | Degradação graciosa já garante veredito; UI mostra ausências |
| Escopo grande (API+SSE+React) | médio | médio | Entregar Modo Engenharia só; histórico é Should |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Teste da API: `POST /debate` (vozes fake) emite eventos SSE e persiste; `GET /debate/{id}` recupera
- [ ] Front buildando (`vite build`) e consumindo o SSE em dev (smoke manual)

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-plan` | reversa |
