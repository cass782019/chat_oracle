# Legacy Impact — 002-gateway-ias

> Gerado por reversa-coding em 2026-06-01.
> Feature: `002-gateway-ias`. Âncora: `_reversa_sdd/architecture.md`,
> `_reversa_sdd/domain.md`.

## 1. Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|-----------------|-----------|------|------------|---------------|
| `backend/gateway_ias/__init__.py` | gateway-ias | componente-novo | LOW | API pública invoke/invoke_many + registry |
| `backend/gateway_ias/models.py` | gateway-ias | componente-novo | LOW | Voz, StatusVoz, ResultadoVoz |
| `backend/gateway_ias/base.py` | gateway-ias | componente-novo | LOW | Contrato VoiceAdapter + AdapterError |
| `backend/gateway_ias/executor.py` | gateway-ias | componente-novo | MEDIUM | Timeout, retry, isolamento de falha (núcleo da robustez) |
| `backend/gateway_ias/claude_adapter.py` | gateway-ias | delta-de-contrato-externo | LOW | Consome proxyclaude HTTP (não o modifica) |
| `backend/gateway_ias/deepseek_adapter.py` | gateway-ias | delta-de-contrato-externo | LOW | Consome API DeepSeek; chave via secrets-config |
| `backend/gateway_ias/gemini_adapter.py` | gateway-ias | delta-de-contrato-externo | LOW | Subprocess gemini CLI |
| `backend/gateway_ias/codex_adapter.py` | gateway-ias | delta-de-contrato-externo | LOW | Subprocess codex CLI |
| `backend/tests/test_gateway_ias.py` | gateway-ias | regra-nova | LOW | 5 cenários Gherkin |
| `backend/tests/smoke_gateway.py` | gateway-ias | regra-nova | LOW | Smoke por voz |

## 2. Diff conceitual por componente

**gateway-ias (componente-novo):** segundo componente do Chat Oracle. Generaliza o
padrão de runners do `adversarial-harness` (`reviewer_runners.sh`) para Python:
fan-out de vozes heterogêneas com timeout, retry/backoff e classificação de
status, isolando falhas. **Consome** o `secrets-config` (feature 001) para a
chave do DeepSeek e o contrato HTTP do `proxyclaude` para a voz Claude — sem
modificar nenhum dos dois.

Nenhum arquivo de `proxyclaude/` ou `adversarial-harness/` foi modificado. Os
adapters apenas **consomem** contratos externos existentes
(`interfaces/proxyclaude-http.md`, `interfaces/deepseek-rest.md`) e os CLIs.

## 3. Preservadas (regras 🟢 do domain.md intactas)

- RN-01 (nunca trava) — **preservada e reaplicada**: toda falha de voz vira
  status, não exceção.
- RN-07 (watchdog/timeout) — preservada e reaplicada como timeout por voz.
- RN-08 (precedência de credencial) — preservada; usada via secrets-config.
- RN-09 (retry/backoff/quota) — preservada e reaplicada no executor.
- RN-10 a RN-13 (proxyclaude) — intactas; o proxy não foi tocado.
- RN-02..RN-06 (agregação/gates do harness) — intactas.

## 4. Modificadas (regras 🟢 alteradas ou removidas)

Nenhuma regra 🟢 do legado foi alterada ou removida. Feature puramente aditiva.

> RN-14 (🔴 `Usage` tokens=0): herdada — `ResultadoVoz.tokens=0` quando a voz não
> reporta consumo. Não resolvida aqui; permanece para caveman-layer/export-metricas.
