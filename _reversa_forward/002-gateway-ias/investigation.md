# Investigation: gateway-ias

> Feature `002-gateway-ias`. Data: 2026-06-01.

## 1. Problema técnico

Acessar 4 vozes de IA heterogêneas (HTTP OpenAI-compat, REST, dois CLIs) por uma
interface única, com timeout, retry e isolamento de falha, de modo que o
orquestrador-debate não conheça os detalhes de transporte.

## 2. Padrão de referência

O `adversarial-harness` (`reviewer_runners.sh`) já roda reviewers heterogêneos
(codex/gemini via CLI, deepseek via REST) em paralelo, com retry/backoff,
quota-cooldown e watchdog. O gateway transpõe esse padrão para Python.

## 3. Flags de CLI confirmadas (via `--help`, 2026-06-01)

### Gemini CLI
- Modo headless: `gemini -p "<prompt>"` (ou `--prompt`). Default é interativo.
- `-m, --model <modelo>` para escolher o modelo.
- `-o, --output-format text|json|stream-json` — usar `text` no MVP.
- `--approval-mode plan` = **read-only** (não executa tools) — adequado a uma
  voz de debate; evita efeitos colaterais.
- Comando do adapter (MVP): `gemini -p "<prompt>" --approval-mode plan -o text`.

### Codex CLI
- Subcomando não-interativo: `codex exec "<prompt>"` (alias `codex e`).
- `-c key=value` para overrides de config.
- Comando do adapter (MVP): `codex exec "<prompt>"`, stdout como texto.

> Risco: ambos os CLIs podem mudar flags entre versões. O adapter centraliza o
> comando num único ponto e há teste de fumaça por CLI.

## 4. Contrato do proxyclaude (consumido)

`POST http://localhost:8000/v1/chat/completions` (OpenAI-compat), corpo
`{model, messages:[{role,content}], stream:false}`. Resposta
`{choices:[{message:{content}}], model, usage}`. Modelos: `claude-opus-4-6`
(default), `claude-sonnet-4-6`, `claude-haiku-4-5-20251001`. Fonte:
`_reversa_sdd/code-analysis.md#1`. Detalhe em `interfaces/proxyclaude-http.md`.

## 5. Contrato do DeepSeek (consumido)

`POST https://api.deepseek.com/v1/chat/completions`, header
`Authorization: Bearer <DEEPSEEK_API_KEY>`, corpo OpenAI-compat,
`model=deepseek-chat`. Base e modelo vêm de `secrets_config.get_param`
(`DEEPSEEK_API_BASE`, `DEEPSEEK_MODEL`). Detalhe em `interfaces/deepseek-rest.md`.

## 6. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| asyncio puro (httpx) | concorrência natural | subprocess + REST + HTTP misturam mal em async; proxyclaude já sofreu com event loop (RN-13) | Descartada no MVP |
| ThreadPoolExecutor | simples, lida com subprocess e REST | overhead de threads | **Escolhida** (D-09) |
| `requests` para HTTP | já no repo (proxyclaude) | síncrono | **Escolhida** (D-07) |
| Streaming no MVP | UI ao vivo | complexidade nos 4 adapters | Adiada (roadmap) |

## 7. Mapeamento de status (espelha o harness)

| Situação | status do ResultadoVoz |
|----------|------------------------|
| Resposta OK | `executou` |
| 401/403 / sem chave | `sem_auth` |
| 429 / quota / billing | `sem_quota` |
| Timeout / watchdog | `timeout` |
| 5xx / rede / erro desconhecido após retry | `erro_api` |

## 8. Fontes

- `gemini --help`, `codex --help` (capturados nesta sessão).
- `_reversa_sdd/code-analysis.md`, `_reversa_sdd/domain.md` (RN-01/07/08/09).
- `adversarial-harness/.../reviewer_runners.sh` (padrão de runners).
- `backend/secrets_config/` (feature 001, consumida).
