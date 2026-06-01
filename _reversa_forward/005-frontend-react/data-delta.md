# Data-Delta: frontend-react

> Feature `005-frontend-react`. Data: 2026-06-01.

## Resumo

**Sem novas tabelas.** A API reusa o esquema da feature 004 (`memoria-sqlite`).
Esta feature adiciona apenas DTOs de transporte (Pydantic na API, tipos
TypeScript no front) e um sink de streaming em memória.

## DTOs da API (Pydantic, em memória)

```
DebateRequest {
  pergunta: str
  vozes: list[str]
  papeis: dict[str, str] = {}
  rodadas_max: int = 2
  conversa_id: int | None = None
  titulo: str | None = None
}
EventoSSE { rodada, tipo, voz, conteudo, status_voz }
VeredictoSSE { texto, consenso, conflitos, participacao }
```

## Tipos do frontend (TypeScript)

```
type Evento = { rodada: number; tipo: "proposta"|"critica"|"juiz"|"veredito"|"ausencia";
                voz: string | null; conteudo: string; status_voz: string | null }
type Participacao = { voz: string; presente: boolean; motivo: string | null }
type Veredito = { texto: string; consenso: boolean; conflitos: unknown[]; participacao: Participacao[] }
```

## Sinks novos (em memória, não persistem por si)

```
QueueSink(EventSink):  on_event -> queue.put(evento)   # streaming SSE
FanoutSink(EventSink): on_event -> [s.on_event(e) for s in sinks]  # Queue + Sqlite
```

## Novos campos / migrações

n/a — nenhuma mudança de esquema. O banco da feature 004 é reutilizado como está.

## Campos removidos

n/a.
