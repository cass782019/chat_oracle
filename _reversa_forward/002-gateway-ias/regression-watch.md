# Regression Watch — 002-gateway-ias

> Gerado por reversa-coding em 2026-06-01.
> Verificado por `/reversa` (re-extração) em execuções futuras.

## Watch items (peso de regressão — regras 🟢)

> Feature aditiva: nenhuma regra 🟢 do legado foi modificada/removida. Os itens
> abaixo cobrem invariantes 🟢 do novo componente `gateway-ias` e os contratos
> externos que ele consome, para que uma re-extração confirme que seguem válidos.

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|----|--------------------------|------------------------------|---------------------|-------------------|
| W006 | `backend/gateway_ias/executor.py` (invoke_one) | Qualquer falha de voz vira ResultadoVoz com StatusVoz; nunca propaga exceção (RN-01) | presença | invoke()/invoke_many() lançam exceção ao chamador |
| W007 | `backend/gateway_ias/executor.py` | Timeout por voz aborta a chamada e retorna StatusVoz.timeout (RN-07) | presença | Voz lenta trava o gateway além do timeout |
| W008 | `backend/gateway_ias/executor.py` | Erro transitório dispara retry com backoff antes de erro_api (RN-09) | presença | Erro transitório vira erro_api sem retry |
| W009 | `backend/gateway_ias/__init__.py` (invoke_many) | Falha de uma voz não derruba as demais (isolamento) | presença | Uma voz com erro impede o resultado das outras |
| W010 | `interfaces/proxyclaude-http.md` + `claude_adapter.py` | Claude consumido por HTTP OpenAI-compat em CLAUDE_PROXY_URL; proxyclaude não modificado | ausência | Adapter passa a modificar proxyclaude ou muda o contrato |
| W011 | `deepseek_adapter.py` + `secrets-config` | Chave do DeepSeek vem do secrets-config; ausência → sem_auth sem chamar a rede | presença | Chave embutida no código, ou ausência derruba o gateway |

## Observações (regras 🟡 / 🔴 — sem peso de regressão)

- 🔴 RN-14 (tokens=0 quando a voz não reporta): herdada, não resolvida nesta feature.
- 🟡 Streaming (SSE): non-goal do MVP, no roadmap.
- 🟡 Flags de CLI (gemini/codex) podem mudar entre versões — risco operacional.

## Histórico de re-extrações

### Re-extração 2026-06-01

| ID | Veredito | Observação |
|----|----------|------------|
| W006 | 🟢 verde | Falha de voz vira ResultadoVoz, nunca exceção (`executor.py`; test_sem_auth verde) |
| W007 | 🟢 verde | Timeout por voz retorna StatusVoz.timeout (test_timeout verde) |
| W008 | 🟢 verde | Retry com backoff em erro transitório (test_retry verde) |
| W009 | 🟢 verde | invoke_many isola falha entre vozes (test_isolamento verde) |
| W010 | 🟢 verde | Claude consumido por HTTP OpenAI-compat; proxyclaude não modificado |
| W011 | 🟢 verde | Chave DeepSeek vem do secrets-config; ausência → sem_auth sem rede |

## Arquivadas

_(vazio)_
