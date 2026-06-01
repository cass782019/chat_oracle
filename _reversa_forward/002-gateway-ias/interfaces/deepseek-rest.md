# Interface (consumida): DeepSeek — chat completions

> Contrato REST consumido pelo `DeepSeekAdapter`. Chave resolvida via
> `secrets_config.get_secret("DEEPSEEK_API_KEY")`. Fonte: `_reversa_sdd/domain.md#RN-08`.

## Endpoint

`POST {DEEPSEEK_API_BASE}/chat/completions`
(default base `https://api.deepseek.com/v1`).

## Autenticação

Header `Authorization: Bearer <DEEPSEEK_API_KEY>`. Sem chave → o adapter NÃO
chama a rede e retorna `sem_auth` direto (degradação graciosa, RN-01).

## Request

```json
{
  "model": "deepseek-chat",
  "messages": [{"role": "user", "content": "<prompt>"}],
  "stream": false
}
```

`model` vem de `secrets_config.get_param("DEEPSEEK_MODEL")` (default `deepseek-chat`).

## Response (200)

```json
{
  "choices": [{"message": {"role": "assistant", "content": "<texto>"}}],
  "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
}
```

- Texto = `choices[0].message.content`.
- `tokens` = `usage.total_tokens` quando presente, senão 0.

## Erros e mapeamento

| Situação | HTTP | status |
|----------|------|--------|
| OK | 200 | `executou` |
| Chave inválida/ausente | 401/403 (ou pré-checagem) | `sem_auth` |
| Quota/billing | 429 | `sem_quota` |
| Erro do servidor | 5xx | `erro_api` (após retry com backoff) |
| Rede/timeout | — | `timeout` / `erro_api` |

## Idempotência e timeouts

- Não idempotente (geração).
- Retry com backoff até 2x em 429/5xx/rede transitória (RN-09).
- Timeout por chamada configurável (≤180s).
