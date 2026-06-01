# Roadmap: orquestrador-debate — coração do debate adversarial

> Identificador: `003-orquestrador-debate`
> Data: `2026-06-01`
> Requirements: `_reversa_forward/003-orquestrador-debate/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Implementar `backend/orquestrador_debate/` como uma máquina de estados por
rodada. `run_debate(pergunta, vozes, papeis, rodadas_max, sink)` executa:
**proposta** (rodada 1, cada voz proponente responde via `gateway_ias.invoke_many`)
→ **crítica** (rodadas seguintes, cada voz refuta as anteriores) → **juiz**
(uma voz no papel `juiz` recebe as respostas e devolve JSON
`{consenso, conflitos}`) → **parada** (por consenso ou `rodadas_max`) →
**síntese** (papel `sintetizador` produz o veredito final). Cada passo emite um
`Evento` para um `EventSink` injetável (`InMemorySink` no MVP). Degradação
graciosa: voz com status != executou vira ausência registrada e o debate segue;
o resultado sempre carrega a participação por voz. Espelha o `aggregate.jq`
(collect/annotate/decide) e o princípio "nunca trava" (RN-01).

## 2. Princípios aplicados

> `.reversa/principles.md` ausente — sem princípios formais a verificar.

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| n/a | — | n/a |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Pacote `backend/orquestrador_debate/` com máquina de estados por rodada | Modela proposta/crítica/juiz/parada/síntese de forma testável | loop monolítico | 🟢 |
| D-02 | Consenso via papel **juiz-LLM** com saída JSON `{consenso:bool, conflitos:[...]}` | Decisão do usuário; lida com texto livre, espelha juiz do harness | similaridade textual; voto puro | 🟢 |
| D-03 | `juiz.py` parseia JSON tolerante: extrai 1º bloco `{...}`; se falhar, assume sem consenso e registra | LLM pode devolver texto extra ao redor do JSON | exigir JSON estrito | 🟡 |
| D-04 | `EventSink` injetável; `InMemorySink` no MVP; `SqliteSink` depois | Decisão do usuário; desacopla do memoria-sqlite | persistir direto no banco | 🟢 |
| D-05 | Prompts por papel em `papeis.py` (proponente, crítico, revisor-factual, juiz, sintetizador) | Papel molda o prompt; centraliza a engenharia de prompt | prompt fixo único | 🟢 |
| D-06 | Vozes da mesma rodada invocadas em paralelo via `gateway_ias.invoke_many` | Reaproveita o paralelismo/robustez da feature 002 | invocar voz a voz | 🟢 |
| D-07 | Parada: consenso (juiz) OU `rodadas_max` atingido | RF-05; espelha decisão do `aggregate.jq` | só limite; só consenso | 🟢 |
| D-08 | Participação derivada do status das vozes ao longo das rodadas | RF-07; espelha `reviewers_ran` | ignorar ausências | 🟢 |

## 4. Premissas

> Nenhuma premissa de `[DÚVIDA]` — requirements fechado em `/reversa-clarify`.

| Premissa | Origem | Risco se errada |
|----------|--------|-----------------|
| n/a | — | — |

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| orquestrador-debate | `_reversa_sdd/sdd/orquestrador-debate.md` | componente-novo | Máquina de estados do debate |
| gateway-ias | `backend/gateway_ias/` (feature 002) | contrato-consumido | `invoke_many` para as rodadas |
| memoria-sqlite | `_reversa_sdd/sdd/memoria-sqlite.md` | contrato-futuro | `SqliteSink` pluga depois via `EventSink` |
| adversarial-harness | `_reversa_sdd/code-analysis.md#2.3` | espelha-padrão | collect/annotate/decide do aggregate.jq |

## 6. Delta no modelo de dados

- Resumo: **sem banco** nesta feature. DTOs em memória: `Evento`, `Veredito`,
  `Participacao`, `ResultadoDebate`. A persistência real é responsabilidade do
  `SqliteSink` (feature 004), via a interface `EventSink`.
- Detalhe completo em: `_reversa_forward/003-orquestrador-debate/data-delta.md`

## 7. Delta de contratos externos

> Nenhum contrato externo novo. As chamadas a modelos passam pelo `gateway-ias`,
> cujos contratos já estão documentados na feature 002. Diretório `interfaces/`
> omitido.

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| n/a | — | — |

## 8. Plano de migração

n/a — componente novo, sem dado persistido. Pré-requisito operacional: o
`gateway-ias` funcional (feature 002, pronta). Para um debate com Claude real, o
proxyclaude precisa estar rodando; senão a voz vira ausência e o debate segue.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Juiz devolve JSON inválido/poluído | alto | médio | Parser tolerante (D-03): extrai 1º `{...}`; fallback "sem consenso" + evento de aviso |
| Debate não converge nunca | médio | médio | Limite `rodadas_max` (D-07) sempre encerra |
| Custo/latência de N vozes × rodadas + juiz | médio | alto | Paralelismo por rodada (D-06); juiz é 1 chamada/rodada; rodadas_max baixo no MVP; caveman-layer atacará tokens depois |
| Voz do juiz indisponível | médio | médio | Se o juiz falha, orquestrador trata como "sem consenso declarado" e segue até o limite (não trava) |
| Prompt de crítica cresce a cada rodada | médio | médio | Truncar/condensar histórico nas rodadas; caveman-layer (feature futura) comprime |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Testes dos 5 cenários Gherkin passando (gateway e juiz mockados)
- [ ] Smoke: debate com vozes fake produz veredito + participação + eventos no InMemorySink

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-plan` | reversa |
