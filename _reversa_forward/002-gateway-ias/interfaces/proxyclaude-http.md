# Interface (consumida): proxyclaude — chat completions

> Contrato HTTP consumido pelo `ClaudeAdapter`. O proxyclaude NÃO é modificado.
> Fonte: `_reversa_sdd/code-analysis.md#1`, `proxyclaude/server.py`.

## Endpoint

`POST http://localhost:8000/v1/chat/completions` (configurável via `CLAUDE_PROXY_URL`).

## Request

```json
{
  "model": "claude-opus-4-6",
  "messages": [
    {"role": "system", "content": "<system opcional>"},
    {"role": "user", "content": "<prompt>"}
  ],
  "temperature": 1.0,
  "max_tokens": 4096,
  "stream": false
}
```

- `model` fora da lista cai para `claude-opus-4-6` (RN-10).
- Sem mensagem `user` → HTTP 400 (RN-11).

## Response (200)

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "model": "claude-opus-4-6",
  "choices": [{"index": 0, "message": {"role": "assistant", "content": "<texto>"}, "finish_reason": "stop"}],
  "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
}
```

- `usage` sempre 0 (RN-14) → `ResultadoVoz.tokens = 0`.
- Texto da voz = `choices[0].message.content`.

## Erros e mapeamento

| Situação | HTTP | status do ResultadoVoz |
|----------|------|------------------------|
| OK | 200 | `executou` |
| Sem mensagem de usuário | 400 | `erro_api` (erro de uso do adapter; não deve ocorrer) |
| Erro do SDK | 500 | `erro_api` |
| Proxy offline / conexão recusada | — | `erro_api` (após retry) ou `timeout` |

## Idempotência e timeouts

- Não idempotente (geração). Sem retry semântico além do retry de transporte.
- Timeout por chamada configurável (default herdado do executor, ≤180s).
- `stream` fica `false` no MVP (single-shot, D-08).
