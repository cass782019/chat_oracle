# Actions: frontend-react

> Identificador: `005-frontend-react`
> Data: `2026-06-01`
> Roadmap: `_reversa_forward/005-frontend-react/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 20 |
| Paralelizáveis (`[//]`) | 8 |
| Maior cadeia de dependência | 7 (T001→T002→T004→T005→T006→T007→T008) |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Criar o pacote `backend/api/` com `__init__.py` | - | - | `backend/api/__init__.py` | 🟢 | `[X]` |
| T002 | Definir `models_api.py`: Pydantic `DebateRequest` (pergunta, vozes, papeis, rodadas_max, conversa_id, titulo) e modelos de resposta | T001 | - | `backend/api/models_api.py` | 🟢 | `[X]` |
| T003 | Scaffold do frontend Vite+React+TS: `package.json`, `vite.config.ts`, `tsconfig.json`, `index.html`, `src/main.tsx` | - | `[//]` | `frontend/package.json` | 🟡 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T004 | Escrever `tests/test_api.py`: com vozes fake (register_adapter), `GET /debate/stream` emite eventos e persiste; `GET /debate/{id}` recupera; `GET /conversas` lista (usar TestClient) | T002 | - | `backend/tests/test_api.py` | 🟢 | `[X]` |

## Fase 3, Núcleo (API)

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T005 | Implementar `sinks.py`: `QueueSink` (EventSink → `queue.Queue`) e `FanoutSink` (encaminha a vários sinks) | T002 | `[//]` | `backend/api/sinks.py` | 🟢 | `[X]` |
| T006 | Implementar `debate_service.py`: cria conversa/debate no memoria_sqlite, roda `run_debate` em thread com `FanoutSink` (Queue+Sqlite) e conexão SQLite própria da thread; gerador SSE drena a fila até sentinela; salva participação+veredito no fim | T005 | - | `backend/api/debate_service.py` | 🟢 | `[X]` |
| T007 | Implementar `app.py`: FastAPI com `GET /debate/stream` (StreamingResponse text/event-stream), `GET /debate/{id}`, `GET /conversas`, CORS para localhost:5173 | T006 | - | `backend/api/app.py` | 🟢 | `[X]` |
| T008 | Rodar `tests/test_api.py` e garantir verde; ajustar service/app se necessário | T007, T004 | - | `backend/tests/test_api.py` | 🟢 | `[X]` |

## Fase 3, Núcleo (Front)

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T009 | `src/types.ts`: tipos TS Evento, Participacao, Veredito, DebateConfig | T003 | `[//]` | `frontend/src/types.ts` | 🟢 | `[X]` |
| T010 | `src/api.ts`: client REST (`getDebate`, `getConversas`) e URL base configurável | T009 | `[//]` | `frontend/src/api.ts` | 🟢 | `[X]` |
| T011 | `src/hooks/useDebateSSE.ts`: abre `EventSource` para `GET /debate/stream`, acumula eventos por rodada e captura o veredito | T009 | - | `frontend/src/hooks/useDebateSSE.ts` | 🟡 | `[X]` |

## Fase 4, Integração (Front componentes)

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T012 | `PerguntaForm.tsx`: campo de pergunta + seleção de vozes + rodadas; dispara o debate | T009 | `[//]` | `frontend/src/components/PerguntaForm.tsx` | 🟢 | `[X]` |
| T013 | `DebateAoVivo.tsx`: renderiza eventos agrupados por rodada (proposta/crítica/juiz) | T009 | `[//]` | `frontend/src/components/DebateAoVivo.tsx` | 🟢 | `[X]` |
| T014 | `Veredito.tsx`: exibe o veredito final destacado (texto, consenso, conflitos) | T009 | `[//]` | `frontend/src/components/Veredito.tsx` | 🟢 | `[X]` |
| T015 | `RodapeParticipacao.tsx`: status por voz (presente ✅ / ausente ⚠️ + motivo) | T009 | `[//]` | `frontend/src/components/RodapeParticipacao.tsx` | 🟢 | `[X]` |
| T016 | `Historico.tsx`: lista conversas (GET /conversas) e reabre um debate (GET /debate/{id}) | T010 | `[//]` | `frontend/src/components/Historico.tsx` | 🟡 | `[X]` |
| T017 | `App.tsx`: monta o Modo Engenharia ligando form → useDebateSSE → DebateAoVivo + Veredito + RodapeParticipacao + Historico; estados vazio/carregando/erro/sucesso | T011, T012, T013, T014, T015, T016 | - | `frontend/src/App.tsx` | 🟢 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T018 | Estilos mínimos (CSS) para legibilidade do debate, veredito e rodapé | T017 | `[//]` | `frontend/src/App.css` | 🟢 | `[X]` |
| T019 | Verificar build do front (`tsc`/`vite build` se o ambiente permitir; senão validar tipos por inspeção) | T017 | - | `frontend/` | 🟡 | `[X]` |
| T020 | README da feature: como subir API (uvicorn) e front (vite), fluxo do Modo Engenharia | - | `[//]` | `frontend/README.md` | 🟢 | `[X]` |

## Notas de execução

<!-- Reservado para /reversa-coding registrar avisos durante a execução. -->

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-to-do` | reversa |
