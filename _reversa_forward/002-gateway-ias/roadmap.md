# Roadmap: gateway-ias — interface única das vozes de IA

> Identificador: `002-gateway-ias`
> Data: `2026-06-01`
> Requirements: `_reversa_forward/002-gateway-ias/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Implementar um pacote Python `backend/gateway_ias/` que expõe `invoke(voz,
prompt, params) -> ResultadoVoz` sobre quatro adaptadores que compartilham um
mesmo contrato (`VoiceAdapter`). `ClaudeAdapter` fala HTTP OpenAI-compat com o
proxyclaude em `localhost:8000`; `DeepSeekAdapter` chama a API REST do DeepSeek
lendo a chave via `secrets_config.get_secret`; `GeminiAdapter` e `CodexAdapter`
executam os CLIs em modo não-interativo via subprocess (`gemini -p`,
`codex exec`). Cada chamada é envolta por um executor comum que aplica timeout,
classifica o status (`executou`/`sem_auth`/`sem_quota`/`timeout`/`erro_api`),
faz retry com backoff em erro transitório e **garante isolamento de falha**: o
erro de uma voz vira status, nunca exceção ao chamador (RN-01 do domain.md). No
MVP é single-shot (sem streaming). Consome o `secrets-config` (feature 001) e é
pré-requisito do `orquestrador-debate`.

## 2. Princípios aplicados

> `.reversa/principles.md` ausente — sem princípios formais a verificar.

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| n/a | — | n/a |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Pacote Python `backend/gateway_ias/` com contrato `VoiceAdapter` | Isola transporte por voz; troca de voz sem mexer no orquestrador | acoplar cada voz no orquestrador | 🟢 |
| D-02 | `ClaudeAdapter` via HTTP OpenAI-compat (`POST /v1/chat/completions`) | proxyclaude já expõe esse contrato (code-analysis 1.x) | chamar API Anthropic paga | 🟢 |
| D-03 | `DeepSeekAdapter` via REST com `secrets_config.get_secret("DEEPSEEK_API_KEY")` | RN-08/RN-05; chave fora do repo | embutir chave | 🟢 |
| D-04 | `GeminiAdapter`: `gemini -p "<prompt>" --approval-mode plan -o text` | flag confirmada (`--help`); `plan` = read-only, sem executar tools | modo interativo; yolo | 🟢 |
| D-05 | `CodexAdapter`: `codex exec "<prompt>"` | subcomando não-interativo confirmado (`--help`) | modo interativo | 🟢 |
| D-06 | Executor comum aplica timeout, retry/backoff e classificação de status | Espelha watchdog (RN-07) e retry/quota (RN-09) do harness | cada adapter reimplementa | 🟢 |
| D-07 | Cliente HTTP via `requests` (já em proxyclaude/requirements) | dependência já presente no repo | httpx; aiohttp | 🟡 |
| D-08 | Single-shot no MVP; streaming no roadmap | decisão do usuário (Esclarecimentos) | SSE já no MVP | 🟢 |
| D-09 | Invocação concorrente das vozes via threads (`ThreadPoolExecutor`) | RF-08; mistura HTTP/REST/subprocess sem async | asyncio puro | 🟡 |

## 4. Premissas

> Nenhuma premissa de `[DÚVIDA]` — requirements fechado em `/reversa-clarify`.

| Premissa | Origem | Risco se errada |
|----------|--------|-----------------|
| n/a | — | — |

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| gateway-ias | `_reversa_sdd/sdd/gateway-ias.md` | componente-novo | Interface única + 4 adapters |
| secrets-config | `backend/secrets_config/` (feature 001) | contrato-consumido | `get_secret` para credenciais |
| proxyclaude | `_reversa_sdd/code-analysis.md#1` | contrato-consumido | Claude via HTTP OpenAI-compat (não modifica o proxy) |
| orquestrador-debate | `_reversa_sdd/sdd/orquestrador-debate.md` | contrato-novo (futuro consumidor) | Vai chamar `invoke`; fora desta feature |

## 6. Delta no modelo de dados

- Resumo das mudanças: **sem banco**. Um único DTO em memória `ResultadoVoz`
  (`voz`, `status`, `texto`, `latencia_ms`, `tokens`). Reaproveita os enums de
  estado já vistos no harness (RN da `domain.md`).
- Detalhe completo em: `_reversa_forward/002-gateway-ias/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| proxyclaude chat completions | HTTP (consumido) | `_reversa_forward/002-gateway-ias/interfaces/proxyclaude-http.md` |
| DeepSeek chat completions | HTTP REST (consumido) | `_reversa_forward/002-gateway-ias/interfaces/deepseek-rest.md` |
| Gemini CLI / Codex CLI | subprocess (consumido) | descrito no roadmap (D-04/D-05) e investigation |

## 8. Plano de migração

n/a — componente novo, sem dado persistido. Pré-requisito operacional: o
proxyclaude precisa estar rodando em `localhost:8000` para a voz Claude; a key
do DeepSeek precisa estar no `~/.claude/.adversarial.env` para a voz DeepSeek
(degrada para `sem_auth` se ausente).

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Flags de CLI mudam entre versões | médio | médio | Adapter centraliza o comando; teste de fumaça por CLI; flags confirmadas via `--help` |
| Subprocess trava sem timeout | alto | médio | Timeout por voz (D-06) com `kill` ao expirar, espelhando watchdog RN-07 |
| proxyclaude offline derruba o gateway | médio | médio | Isolamento de falha: voz Claude retorna `erro_api`/`timeout`, demais seguem |
| Tokens não reportados por todas as vozes | baixo | alto | `tokens` é best-effort; 0 quando a voz não reporta (alinhado a RN-14) |
| Subprocess no Windows com encoding/shell | médio | médio | Capturar stdout em utf-8, sem shell=True; testar em PowerShell |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Testes cobrindo os 5 cenários Gherkin do requirements passando (com adapters mockados)
- [ ] Smoke real: `invoke(claude)` contra proxyclaude vivo retorna `executou` (manual)

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-plan` | reversa |
