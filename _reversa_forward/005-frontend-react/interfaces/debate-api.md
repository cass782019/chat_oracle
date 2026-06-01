# Interface (produzida): Chat Oracle Debate API

> Contrato HTTP exposto por `backend/api/` (FastAPI) e consumido pelo frontend.
> Base: `http://localhost:8100` (configurável). Padrão herdado do proxyclaude.

## POST /debate  (SSE)

Inicia um debate e transmite os eventos ao vivo.

**Request** (JSON):
```json
{
  "pergunta": "Qual a melhor abordagem para X?",
  "vozes": ["claude", "deepseek", "gemini", "codex"],
  "papeis": {"juiz": "deepseek", "sintetizador": "claude"},
  "rodadas_max": 2,
  "conversa_id": null,
  "titulo": "Sessão de Bruno"
}
```

**Response:** `text/event-stream`. Frames SSE, um por evento do debate:
```
event: debate_iniciado
data: {"debate_id": 12}

event: evento
data: {"rodada": 1, "tipo": "proposta", "voz": "claude", "conteudo": "...", "status_voz": "executou"}

event: evento
data: {"rodada": 2, "tipo": "juiz", "voz": "deepseek", "conteudo": "{...}", "status_voz": "executou"}

event: veredito
data: {"texto": "...", "consenso": false, "conflitos": [...], "participacao": [{"voz":"codex","presente":false,"motivo":"sem_auth"}]}

event: fim
data: {"debate_id": 12}
```

- O primeiro frame traz o `debate_id` (persistido). Eventos seguem em tempo real.
- Erros de voz NÃO interrompem o stream (degradação graciosa); aparecem como
  `tipo: ausencia`.
- Falha interna → `event: erro` com `{"detalhe": "..."}` e fim do stream.

## GET /debate/{id}

Recupera um debate persistido.

**Response (200):**
```json
{
  "id": 12, "pergunta": "...", "vozes": [...], "papeis": {...},
  "eventos": [{"rodada":1,"tipo":"proposta","voz":"claude","conteudo":"..."}],
  "participacao": [{"voz":"codex","presente":0,"motivo":"sem_auth"}],
  "veredito": {"texto":"...","consenso":0,"conflitos":"[]"}
}
```
- 404 se o id não existe.

## GET /conversas

Lista conversas (histórico).

**Query:** `tag` (opcional), `desde` (ISO 8601, opcional).
**Response (200):** `[{"id":1,"titulo":"...","tags":"...","criado_em":"..."}]`

## Erros e timeouts

| Situação | HTTP | Comportamento |
|----------|------|---------------|
| Pergunta vazia | 400 | `{"detalhe": "pergunta obrigatória"}` |
| Debate inexistente | 404 | em `GET /debate/{id}` |
| Erro interno | 500 ou `event: erro` | no SSE, fecha o stream com `event: erro` |
| Sem timeout fixo no SSE | — | o stream dura o debate; o watchdog por voz (gateway) limita cada voz |

## CORS

Permitido apenas a origem do dev server (`http://localhost:5173`) no MVP.
