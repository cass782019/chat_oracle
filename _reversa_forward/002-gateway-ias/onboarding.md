# Onboarding: gateway-ias

> Feature `002-gateway-ias` — passo a passo para testar pela primeira vez.
> Data: 2026-06-01.

## Pré-requisitos

- Python 3.10+ (a máquina tem 3.13).
- `secrets_config` disponível (feature 001, em `backend/`).
- Para a voz Claude: proxyclaude rodando em `localhost:8000` (`proxyclaude/start.bat`).
- Para a voz DeepSeek: `DEEPSEEK_API_KEY` em `~/.claude/.adversarial.env`.
- Para Gemini/Codex: CLIs `gemini` e `codex` instalados e autenticados (já estão).

## Passo a passo

1. **Testes unitários (adapters mockados):**
   ```
   cd backend
   python -m unittest tests.test_gateway_ias -v
   ```
   Esperado: cenários de invocação uniforme, sem_auth, timeout, isolamento de
   falha e retry — todos verdes.

2. **Smoke Claude (proxy vivo):** com o proxyclaude rodando,
   ```python
   from gateway_ias import invoke
   r = invoke("claude", "Diga ola em uma palavra.")
   print(r.status, r.latencia_ms, repr(r.texto[:40]))
   ```
   Esperado: `executou`, latência > 0, texto não vazio.

3. **Smoke DeepSeek:** com a key configurada,
   ```python
   print(invoke("deepseek", "Diga ola em uma palavra.").status)   # executou
   ```
   Sem a key: esperado `sem_auth`, sem exceção.

4. **Smoke Gemini/Codex:**
   ```python
   print(invoke("gemini", "Diga ola em uma palavra.").status)
   print(invoke("codex",  "Diga ola em uma palavra.").status)
   ```
   Esperado: `executou` (ou `sem_auth` se o CLI não estiver logado), nunca crash.

5. **Isolamento de falha:** desligue o proxyclaude e invoque as 4 vozes; a voz
   Claude retorna `erro_api`/`timeout` e as demais seguem normalmente.

## Resultado esperado

- Mesma assinatura `invoke(voz, prompt)` para as 4 vozes.
- Falha de uma voz nunca derruba as outras nem lança exceção.
- Status corretamente classificado por voz.
- Credenciais nunca aparecem em log (herdado do secrets-config).

## Como reverter

Componente novo e isolado em `backend/gateway_ias/`. Para desabilitar, basta não
importá-lo; nada do proxyclaude nem do harness é alterado.
