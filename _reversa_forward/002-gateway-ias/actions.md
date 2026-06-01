# Actions: gateway-ias

> Identificador: `002-gateway-ias`
> Data: `2026-06-01`
> Roadmap: `_reversa_forward/002-gateway-ias/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 15 |
| Paralelizáveis (`[//]`) | 5 |
| Maior cadeia de dependência | 8 (T001→T002→T003→T005→T006→T010→T011→T013) |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Criar o pacote `backend/gateway_ias/` com `__init__.py` inicial | - | - | `backend/gateway_ias/__init__.py` | 🟢 | `[X]` |
| T002 | Definir `models.py`: enums `Voz` (claude, deepseek, gemini, codex) e `StatusVoz` (executou, sem_auth, sem_quota, timeout, erro_api) e dataclass `ResultadoVoz` (voz, status, texto, latencia_ms, tokens) | T001 | - | `backend/gateway_ias/models.py` | 🟢 | `[X]` |
| T003 | Definir o contrato `VoiceAdapter` (base): método `call(prompt, params) -> texto` e mapeamento de exceção para `StatusVoz` | T002 | - | `backend/gateway_ias/base.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T004 | Escrever os testes dos 5 cenários Gherkin com adapters mockados: invocação uniforme, voz sem credencial (sem_auth), timeout, isolamento de falha entre vozes, retry em erro transitório | T003 | `[//]` | `backend/tests/test_gateway_ias.py` | 🟢 | `[X]` |

## Fase 3, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T005 | Implementar `executor.py`: envolve um `VoiceAdapter` com timeout por chamada, retry com backoff em erro transitório e classificação do `StatusVoz`; mede latência; nunca propaga exceção (RN-01/07/09) | T003 | - | `backend/gateway_ias/executor.py` | 🟢 | `[X]` |
| T006 | Implementar `claude_adapter.py`: HTTP `POST {CLAUDE_PROXY_URL}/chat/completions` via requests; texto de `choices[0].message.content` (interfaces/proxyclaude-http) | T005 | `[//]` | `backend/gateway_ias/claude_adapter.py` | 🟢 | `[X]` |
| T007 | Implementar `deepseek_adapter.py`: REST com `secrets_config.get_secret`; sem chave retorna sem_auth sem chamar a rede; 429→sem_quota (interfaces/deepseek-rest) | T005 | `[//]` | `backend/gateway_ias/deepseek_adapter.py` | 🟢 | `[X]` |
| T008 | Implementar `gemini_adapter.py`: subprocess `gemini -p "<prompt>" --approval-mode plan -o text`, captura stdout utf-8, sem shell | T005 | `[//]` | `backend/gateway_ias/gemini_adapter.py` | 🟢 | `[X]` |
| T009 | Implementar `codex_adapter.py`: subprocess `codex exec "<prompt>"`, captura stdout utf-8, sem shell | T005 | `[//]` | `backend/gateway_ias/codex_adapter.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T010 | Registrar adapters por `Voz` e expor `invoke(voz, prompt, params) -> ResultadoVoz` no `__init__.py`, ligando ao executor | T006, T007, T008, T009 | - | `backend/gateway_ias/__init__.py` | 🟢 | `[X]` |
| T011 | Expor `invoke_many(vozes, prompt, params)` que invoca vozes em paralelo via `ThreadPoolExecutor`, isolando falhas (D-09) | T010 | - | `backend/gateway_ias/__init__.py` | 🟡 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T012 | README do módulo: uso de `invoke`/`invoke_many`, vozes suportadas, mapeamento de status, pré-requisitos por voz | - | `[//]` | `backend/gateway_ias/README.md` | 🟢 | `[X]` |
| T013 | Rodar os testes (T004) e garantir os 5 cenários verdes; ajustar o núcleo se algum falhar | T010, T011 | - | `backend/tests/test_gateway_ias.py` | 🟢 | `[X]` |
| T014 | Smoke por voz: script que invoca cada voz e imprime status/latência sem expor credencial (claude contra proxy vivo; demais best-effort) | T010 | - | `backend/tests/smoke_gateway.py` | 🟢 | `[X]` |

## Notas de execução

<!-- Reservado para /reversa-coding registrar avisos durante a execução. -->

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-to-do` | reversa |
