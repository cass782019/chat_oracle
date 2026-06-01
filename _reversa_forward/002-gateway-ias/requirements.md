# Requirements: gateway-ias — interface única das vozes de IA

> Identificador: `002-gateway-ias`
> Data: `2026-06-01`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Camada que expõe as quatro vozes de IA do Chat Oracle (Claude via proxyclaude,
DeepSeek via API, Gemini via CLI, Codex via CLI) atrás de uma interface única
`invoke(voz, prompt, params)`, devolvendo sempre um resultado padronizado com
status, texto, latência e tokens. Isola a falha de uma voz para que nunca
derrube as demais, consumindo o `secrets-config` (já implementado) para
credenciais. É pré-requisito direto do `orquestrador-debate`.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/gateway-ias.md#6-requisitos-funcionais` | RF-01..RF-07 (interface única, adaptadores, timeout, classificação de status, retry) | 🟢 |
| `_reversa_sdd/domain.md#RN-01` | Orquestrador nunca trava; falha vira status, não exceção | 🟢 |
| `_reversa_sdd/domain.md#RN-07` | Watchdog 180s mata reviewer preso → `failed_timeout` (base do timeout por voz) | 🟢 |
| `_reversa_sdd/domain.md#RN-09` | Quota/cooldown e retry com backoff (base do tratamento de erro por voz) | 🟢 |
| `_reversa_sdd/domain.md#RN-08` | Precedência de credencial; resolvida pelo secrets-config | 🟢 |
| `_reversa_sdd/code-analysis.md#1-2` | proxyclaude: endpoint `POST /v1/chat/completions`, schemas OpenAI, SSE | 🟢 |
| `_reversa_sdd/architecture.md#8` | Spec Impact Matrix: gateway-ias reusa proxyclaude + DeepSeek + CLIs | 🟢 |
| `backend/secrets_config/` (código novo) | `get_secret(nome)` tri-estado para credenciais | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| orquestrador-debate (consumidor interno) | Obter a resposta de uma voz de forma uniforme | Chama `invoke(claude, prompt)` e recebe `ResultadoVoz` padronizado |
| Bruno (engenheiro de IA) | Selecionar quais vozes participam | Habilita/desabilita vozes; voz sem credencial fica indisponível, não quebra |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Toda voz é acessada pela mesma assinatura `invoke(voz, prompt, params)`. 🟢
   - Origem no legado: n/a (componente-novo)
   - Tipo: nova
2. **RN-02:** A falha de uma voz nunca propaga exceção ao chamador nem derruba outra voz. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-01`
   - Tipo: nova (deriva de regra confirmada)
3. **RN-03:** Toda chamada tem timeout configurável; ao excedê-lo a voz retorna status `timeout`. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-07` (watchdog 180s)
   - Tipo: nova (deriva de regra confirmada)
4. **RN-04:** Erro transitório (rede, 429, 5xx) dispara retry com backoff; persistindo, vira `erro_api`. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-09`
   - Tipo: nova (deriva de regra confirmada)
5. **RN-05:** Credenciais nunca são lidas no gateway; vêm do `secrets-config` via `get_secret`. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-08`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve expor `invoke(voz, prompt, params)` única para as 4 vozes | Must | Chamadas com `voz=claude` e `voz=deepseek` usam a mesma assinatura e retornam `ResultadoVoz` | 🟢 |
| RF-02 | O sistema deve adaptar Claude via HTTP OpenAI-compat em `localhost:8000` | Must | Resposta do proxyclaude chega normalizada no campo `texto` | 🟢 |
| RF-03 | O sistema deve adaptar DeepSeek via API REST lendo a chave do `secrets-config` | Must | Chamada DeepSeek funciona sem chave em arquivo versionado | 🟢 |
| RF-04 | O sistema deve adaptar Gemini e Codex executando seus CLIs como subprocesso | Must | Saída do CLI é capturada e normalizada no campo `texto` | 🟢 |
| RF-05 | O sistema deve aplicar timeout configurável por chamada e abortar a voz ao excedê-lo | Must | Voz que passa do timeout retorna status `timeout` | 🟢 |
| RF-06 | O sistema deve classificar o resultado como `executou`, `sem_auth`, `sem_quota`, `timeout` ou `erro_api` | Must | Falha de auth retorna `sem_auth`, distinto de `erro_api` | 🟢 |
| RF-07 | O sistema deve aplicar retry com backoff em erro transitório de rede | Should | Erro 429 dispara até 2 retentativas antes de falhar | 🟡 |
| RF-08 | O sistema deve permitir invocar várias vozes em paralelo de forma independente | Should | 4 vozes chamadas concorrentemente retornam resultados independentes | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Overhead do gateway < 50ms além do tempo do modelo | `_reversa_sdd/sdd/gateway-ias.md#7` | 🟡 |
| Robustez | Isolamento de falha: uma voz nunca propaga exceção a outra | `_reversa_sdd/domain.md#RN-01` | 🟢 |
| Segurança | Credencial nunca em log nem em repo; mascarada (via secrets-config) | `_reversa_sdd/domain.md#RN-08`, `backend/secrets_config/masking.py` | 🟢 |
| Observabilidade | Registrar voz, status e latência por chamada, sem registrar a chave | `_reversa_sdd/sdd/gateway-ias.md#12` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: invocação uniforme de uma voz
  Dado que o proxyclaude está acessível em localhost:8000
  Quando o orquestrador chama invoke(claude, prompt)
  Então recebe um ResultadoVoz com status executou e texto preenchido

Cenário: voz sem credencial não derruba o gateway
  Dado que a chave do DeepSeek está ausente no secrets-config
  Quando o orquestrador chama invoke(deepseek, prompt)
  Então recebe um ResultadoVoz com status sem_auth e texto vazio, sem exceção

Cenário: timeout de uma voz
  Dado que uma voz não responde dentro do timeout configurado
  Quando o gateway aguarda além do limite
  Então a voz é abortada e retorna status timeout

Cenário: isolamento de falha entre vozes
  Dado que a voz Codex falha e as demais respondem
  Quando o orquestrador invoca as 4 vozes
  Então as 3 vozes saudáveis retornam executou e Codex retorna seu status de falha

Cenário: erro transitório dispara retry
  Dado que a API DeepSeek responde 429 transitório
  Quando o gateway invoca a voz
  Então ele tenta novamente com backoff antes de classificar como erro_api
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Interface única é a razão do componente |
| RF-02 | Must | Claude é a voz base sem custo de API |
| RF-03 | Must | DeepSeek é a segunda voz, consome secrets-config |
| RF-04 | Must | Gemini e Codex completam o elenco de 4 vozes |
| RF-05 | Must | Timeout protege o debate de voz travada |
| RF-06 | Must | Classificação de status alimenta o reviewers_ran do orquestrador |
| RF-07 | Should | Retry melhora resiliência, negociável |
| RF-08 | Should | Paralelismo otimiza latência do debate |

## 9. Esclarecimentos

### Sessão 2026-06-01

- **Q:** Como invocar Gemini e Codex CLI para capturar a saída de texto?
  **R:** Via **subprocess em modo não-interativo** (ex.: `gemini -p "<prompt>"`, `codex exec "<prompt>"`), capturando stdout como texto — mesmo padrão do `adversarial-harness` (`reviewer_runners.sh`). As flags exatas por CLI serão confirmadas no `/reversa-plan`. (Fecha RF-04.)
- **Q:** Streaming (SSE) entra no gateway-ias ou fica para depois?
  **R:** **Single-shot no MVP.** O gateway retorna `ResultadoVoz` completo por chamada; o debate agrega respostas completas por rodada. Streaming (SSE do proxyclaude + chunks de CLI) fica no **roadmap**. (Vira non-goal do MVP desta feature.)

## 10. Lacunas

> Nenhuma lacuna pendente. As duas dúvidas foram resolvidas na Sessão 2026-06-01 (ver Esclarecimentos). O detalhe das flags exatas de cada CLI será confirmado empiricamente no `/reversa-plan`.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-requirements` | reversa |
