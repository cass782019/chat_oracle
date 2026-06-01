# Investigation: frontend-react

> Feature `005-frontend-react`. Data: 2026-06-01.

## 1. Problema técnico

Dar interface ao Chat Oracle e ligá-la ao backend Python (4 módulos sem
servidor), transmitindo o debate ao vivo e persistindo, no Modo Engenharia.

## 2. Padrão de referência: proxyclaude

O `proxyclaude/server.py` (`_reversa_sdd/code-analysis.md#1`) já demonstra
FastAPI + `StreamingResponse` com `text/event-stream` e a lição crítica de
**rodar trabalho síncrono/bloqueante numa thread** para não travar o event loop
do uvicorn (RN-13). A API desta feature segue o mesmo padrão.

## 3. SSE sobre o EventSink existente

O orquestrador (feature 003) já chama `sink.on_event(evento)` para cada passo,
em tempo real, durante `run_debate`. Logo:

```
queue = Queue()
fan = FanoutSink([QueueSink(queue), SqliteSink(db, debate_id)])
threading.Thread(target=lambda: (run_debate(..., sink=fan), queue.put(SENTINELA))).start()
def gen():
    while True:
        ev = queue.get()
        if ev is SENTINELA: break
        yield sse_frame("evento", ev)
```

A `SqliteSink` grava enquanto o `QueueSink` transmite — sem duplicar lógica.

## 4. SQLite e threads

`sqlite3` proíbe usar a MESMA conexão em threads diferentes por padrão. Solução:
abrir a conexão **dentro da thread** do debate (ou passar `check_same_thread=False`
com cuidado). Plano: a thread do debate cria sua própria conexão via
`memoria_sqlite.init(path)`; a leitura (`GET /debate`) usa outra conexão no
handler. Cada conexão é curta.

## 5. Frontend (Vite + React + TypeScript)

- `EventSource` consome SSE. Observação: `EventSource` nativo é GET-only; como o
  `POST /debate` carrega corpo JSON, duas opções: (a) `POST /debate` que retorna
  um `debate_id` + `GET /debate/{id}/stream` (SSE GET); (b) usar `fetch` com
  `ReadableStream` para POST+SSE. **Decisão de plano:** expor o SSE como
  `GET /debate/stream?...` ou padrão (a) para usar `EventSource` nativo.
- Componentes: `PerguntaForm`, `DebateAoVivo` (agrupa por rodada), `Veredito`,
  `RodapeParticipacao`, `Historico`. Hook `useDebateSSE`. Cliente `api.ts`.

## 6. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| SSE via GET + debate_id | usa EventSource nativo | 2 chamadas (cria, depois stream) | **Provável no plano** |
| POST+fetch stream | 1 chamada | parsing SSE manual no front | Alternativa |
| WebSocket | bidirecional | overkill para um fluxo unidirecional | Descartada |
| Polling | simples | menos "ao vivo", mais requests | Descartada (SSE decidido) |

## 7. Fontes

- `proxyclaude/server.py` (SSE + thread), `_reversa_sdd/sdd/frontend-react.md`,
  `_reversa_sdd/personas.md` (Bruno), features 003/004.
- MDN `EventSource`; FastAPI `StreamingResponse`.
