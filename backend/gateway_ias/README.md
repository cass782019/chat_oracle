# gateway_ias

Interface única para as quatro vozes de IA do Chat Oracle. Componente 2 do
vertical slice (feature `002-gateway-ias`). Consome o `secrets_config` (feature
001) para credenciais. Pré-requisito do `orquestrador-debate`.

## Uso

```python
from gateway_ias import invoke, invoke_many

r = invoke("claude", "Resuma X em uma frase.")
if r.executou:
    print(r.texto, r.latencia_ms, r.tokens)
else:
    print("voz indisponivel:", r.status.value)   # nunca lança exceção

# Debate: as 4 vozes em paralelo, falhas isoladas
resultados = invoke_many(["claude", "deepseek", "gemini", "codex"], "Pergunta")
for r in resultados:
    print(r.voz.value, r.status.value)
```

## Vozes e transporte

| Voz | Transporte | Pré-requisito |
|-----|-----------|---------------|
| claude | HTTP OpenAI-compat (`CLAUDE_PROXY_URL`, default `http://localhost:8000/v1`) | proxyclaude rodando |
| deepseek | API REST | `DEEPSEEK_API_KEY` no secrets_config |
| gemini | CLI `gemini -p "<prompt>" --approval-mode plan -o text` | gemini CLI logado |
| codex | CLI `codex exec "<prompt>"` | codex CLI logado |

## Mapeamento de status (espelha o harness)

| status | significado |
|--------|-------------|
| `executou` | resposta OK |
| `sem_auth` | sem credencial / CLI ausente |
| `sem_quota` | rate limit / quota |
| `timeout` | excedeu o timeout por voz |
| `erro_api` | erro de rede/servidor após retry |

## Garantias

- Mesma assinatura `invoke(voz, prompt, params)` para todas as vozes.
- Falha de uma voz **nunca** derruba outra nem lança exceção (RN-01).
- Timeout por chamada (default 180s) e retry com backoff em erro transitório.
- Credenciais nunca em log (herdado do secrets_config).

## Não-objetivos do MVP

- Streaming (SSE) — roadmap.
- Medição real de tokens quando a voz não reporta (`tokens=0`).
