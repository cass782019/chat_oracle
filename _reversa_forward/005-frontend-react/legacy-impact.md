# Legacy Impact — 005-frontend-react

> Gerado por reversa-coding em 2026-06-01.
> Feature: `005-frontend-react`. Âncora: `_reversa_sdd/architecture.md`,
> `_reversa_sdd/domain.md`, `_reversa_sdd/code-analysis.md#1` (proxyclaude/SSE).

## 1. Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|-----------------|-----------|------|------------|---------------|
| `backend/api/app.py` | api | componente-novo / delta-de-contrato-externo | MEDIUM | Endpoints SSE + REST (contrato HTTP produzido) |
| `backend/api/debate_service.py` | api | componente-novo | MEDIUM | run_debate em thread + SSE + persistência |
| `backend/api/sinks.py` | api | componente-novo | LOW | QueueSink/FanoutSink (EventSink) |
| `backend/api/models_api.py` | api | componente-novo | LOW | DTOs Pydantic |
| `backend/tests/test_api.py` | api | regra-nova | LOW | Testes TestClient + SSE |
| `frontend/**` | frontend | componente-novo | MEDIUM | App React/TS Modo Engenharia |

## 2. Diff conceitual por componente

**api (componente-novo + contrato-externo):** expõe pela primeira vez o backend
como serviço HTTP. `GET /debate/stream` é SSE — um `QueueSink` + `FanoutSink`
(Queue + `SqliteSink`) transmite **e** persiste o debate no mesmo fluxo de
eventos. `run_debate` roda numa **thread** com conexão SQLite própria,
exatamente como o `proxyclaude` faz para não travar o event loop (RN-13). Reusa
as 4 features anteriores sem alterá-las.

**frontend (componente-novo):** React + TypeScript (Vite). `useDebateSSE`
consome o `EventSource`, agrupa eventos por rodada e captura o veredito; UI do
Modo Engenharia com rodapé de participação. Type-check e `vite build` passam.

Nenhum arquivo das features 001-004 nem dos módulos legados foi modificado.

## 3. Preservadas (regras 🟢 do domain.md intactas)

- RN-01 (nunca trava) — reaplicada: `FanoutSink` engole falha de sink; SSE
  emite `event: erro` em vez de derrubar o processo.
- RN-08 (credenciais fora do cliente) — preservada: o navegador nunca vê chaves;
  a API intermedia tudo (secrets-config).
- RN-10..RN-13 (proxyclaude) — intactas; o padrão SSE+thread foi **espelhado**,
  não alterado.
- Demais RN — intactas.

## 4. Modificadas (regras 🟢 alteradas ou removidas)

Nenhuma regra 🟢 do legado foi alterada ou removida. Feature aditiva.

> Mudança de estado para a re-extração: o projeto passa a ter uma **segunda
> aplicação HTTP** (a API do Chat Oracle, além do proxyclaude) e um **frontend**.
> Uma re-extração deve refletir esses novos componentes (ver W023).
