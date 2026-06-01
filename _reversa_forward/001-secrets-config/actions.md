# Actions: secrets-config

> Identificador: `001-secrets-config`
> Data: `2026-06-01`
> Roadmap: `_reversa_forward/001-secrets-config/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 14 |
| Paralelizáveis (`[//]`) | 4 |
| Maior cadeia de dependência | 8 (T001→T002→T004→T006→T007→T008→T010→T013) |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Criar estrutura do pacote `backend/secrets_config/` com `__init__.py` inicial e a pasta `backend/tests/` | - | - | `backend/secrets_config/__init__.py` | 🟢 | `[X]` |
| T002 | Definir `models.py`: enums `Origem` (ambiente, arquivo, config_externa, nenhuma) e `Estado` (presente, ausente, erro_fonte) e dataclass `EntradaConfig` (chave, valor, origem, sensivel, estado) | T001 | - | `backend/secrets_config/models.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T003 | Escrever os testes dos 5 cenários Gherkin do requirements: precedência env sobre arquivo, resolução pelo arquivo, ausência não trava, segredo não aparece em log, arquivo `.env` malformado | T002 | `[//]` | `backend/tests/test_secrets_config.py` | 🟢 | `[X]` |

## Fase 3, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T004 | Implementar `dotenv_parser.py`: parser próprio de `.env` (`CHAVE=valor`), ignora comentários `#` e linhas vazias, faz trim, aceita aspas opcionais, normaliza CRLF; linha malformada gera aviso e é ignorada | T002 | - | `backend/secrets_config/dotenv_parser.py` | 🟡 | `[X]` |
| T005 | Implementar `masking.py`: `logging.Filter` central que redige valores sensíveis conhecidos para forma mascarada (ex.: `sk-***…cd`) antes da emissão | T002 | `[//]` | `backend/secrets_config/masking.py` | 🟡 | `[X]` |
| T006 | Implementar `providers.py`: `EnvProvider`, `FileProvider` (lê `~/.claude/.adversarial.env` via parser), `ExternalConfigProvider`; cadeia com precedência env → arquivo → config externa | T004 | - | `backend/secrets_config/providers.py` | 🟢 | `[X]` |
| T007 | Implementar `resolver.py`: percorre a cadeia, retorna `EntradaConfig` tri-estado (presente/ausente/erro_fonte), registra origem e marca `sensivel`; primeiro valor encontrado vence | T005, T006 | - | `backend/secrets_config/resolver.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T008 | Expor a API pública `get_secret(nome)` e `get_param(nome, default)` no `__init__.py`, ligando ao resolver | T007 | - | `backend/secrets_config/__init__.py` | 🟢 | `[X]` |
| T009 | Carregar parâmetros não sensíveis com defaults (`DEEPSEEK_MODEL=deepseek-chat`, `DEEPSEEK_API_BASE=https://api.deepseek.com/v1`) via `get_param`, marcados `sensivel=false` | T008 | - | `backend/secrets_config/resolver.py` | 🟡 | `[X]` |
| T010 | Implementar recarga sob demanda `reload()` que reavalia a cadeia sem reiniciar o processo (RF-07) | T008 | - | `backend/secrets_config/resolver.py` | 🟡 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T011 | Log de inicialização que registra presença ou ausência por chave (nunca o valor), aplicando o filtro de masking | T008 | `[//]` | `backend/secrets_config/__init__.py` | 🟡 | `[X]` |
| T012 | README curto do módulo: uso, ordem de precedência, formato `.env`, regra de nunca versionar | - | `[//]` | `backend/secrets_config/README.md` | 🟢 | `[X]` |
| T013 | Rodar os testes (T003) e garantir os 5 cenários verdes; ajustar o núcleo se algum falhar | T008, T009, T010, T011 | - | `backend/tests/test_secrets_config.py` | 🟢 | `[X]` |
| T014 | Smoke manual: script que resolve `DEEPSEEK_API_KEY` e confirma `estado=presente` lendo de `~/.claude/.adversarial.env` (proxy do consumo futuro pelo gateway-ias) | T008 | - | `backend/tests/smoke_secrets.py` | 🟢 | `[X]` |

## Notas de execução

<!-- Reservado para /reversa-coding registrar avisos durante a execução. -->

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-to-do` | reversa |
