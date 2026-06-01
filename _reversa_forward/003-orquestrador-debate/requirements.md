# Requirements: orquestrador-debate — coração do debate adversarial

> Identificador: `003-orquestrador-debate`
> Data: `2026-06-01`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Núcleo do Chat Oracle: conduz um debate adversarial entre as vozes de IA em
rodadas com papéis (proponente, crítico, revisor factual, juiz, sintetizador),
agrega um veredito final, aplica um critério de parada explícito e garante
degradação graciosa com transparência total de participação. Consome o
`gateway-ias` (`invoke`/`invoke_many`) e emite eventos estruturados a um sink
injetável (no MVP, em memória; depois, o `memoria-sqlite`).

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/orquestrador-debate.md#6` | RF-01..RF-08 (papéis, rodadas, agregação, parada, degradação, participação, eventos) | 🟢 |
| `_reversa_sdd/domain.md#RN-01` | Orquestrador nunca trava; falha vira status | 🟢 |
| `_reversa_sdd/domain.md#RN-02` | Decisão: block se finding block OU consenso ≥2 com warn/block | 🟢 |
| `_reversa_sdd/domain.md#RN-03` | Solo vs consenso; solo marca [ADJUDIQUE] | 🟢 |
| `_reversa_sdd/code-analysis.md#2.3` | Algoritmo do `aggregate.jq` (collect/annotate/decide) | 🟢 |
| `_reversa_sdd/architecture.md#8` | Spec Impact Matrix: orquestrador-debate espelha adversarial-harness | 🟢 |
| `backend/gateway_ias/` (feature 002) | `invoke(voz, prompt)`, `invoke_many(vozes, prompt)` → ResultadoVoz | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Bruno (engenheiro) | Receber um veredito técnico defensável | Pergunta → debate de 4 vozes → veredito + participação |
| Marina (doutoranda) | Observar o desacordo entre modelos | Vê cada rodada, proposta e refutação; pontos de conflito destacados |
| frontend-react / export-metricas | Consumir a trilha do debate | Recebem eventos estruturados por rodada |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O debate roda em rodadas; rodada 1 é proposta, rodadas seguintes são crítica/refutação. 🟢
   - Tipo: nova
2. **RN-02:** Cada voz recebe um papel; o papel molda o prompt enviado ao gateway. 🟢
   - Tipo: nova
3. **RN-03:** A agregação marca concordância/discordância entre as respostas; veredito sai do papel sintetizador. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-02`, `#RN-03`
   - Tipo: nova (deriva de regra confirmada)
4. **RN-04:** O debate para por consenso atingido OU limite de rodadas, o que ocorrer primeiro. 🟢
   - Tipo: nova
5. **RN-05:** Voz que falha (status != executou) vira ausência registrada a partir daquela rodada; o debate segue (RN-01 do legado). 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-01`
   - Tipo: nova
6. **RN-06:** O resultado final sempre informa a participação por voz (presentes e ausentes + motivo), espelhando `reviewers_ran`. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-01`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve atribuir papéis às vozes e gerar o prompt de cada papel | Must | Cada voz recebe papel e prompt coerente | 🟢 |
| RF-02 | O sistema deve executar a rodada de proposta coletando uma resposta por voz proponente via gateway-ias | Must | Rodada 1 produz uma proposta por proponente | 🟢 |
| RF-03 | O sistema deve executar rodadas de crítica em que cada voz analisa as respostas das outras | Must | Cada crítica referencia propostas anteriores no prompt | 🟢 |
| RF-04 | O sistema deve agregar as saídas em um veredito final pelo papel sintetizador | Must | Veredito cita pontos de concordância e conflito | 🟢 |
| RF-05 | O sistema deve aplicar critério de parada por consenso ou limite de rodadas | Must | Debate para quando consenso ou limite ocorre | 🟢 |
| RF-06 | O sistema deve pular voz com status de falha e seguir com as demais | Must | Debate com 3 de 4 vozes ainda produz veredito | 🟢 |
| RF-07 | O sistema deve registrar a participação por voz (status) no resultado final | Must | Resultado lista presentes e ausentes com motivo | 🟢 |
| RF-08 | O sistema deve emitir eventos estruturados (proposta/critica/veredito/ausencia) a um sink injetável (`EventSink`; `InMemorySink` no MVP) | Should | Cada passo gera um evento entregue ao sink | 🟢 |
| RF-09 | O sistema deve usar uma voz no papel `juiz` para declarar consenso e pontos de conflito em saída estruturada (JSON) por rodada | Must | A saída do juiz indica consenso (bool) e lista de conflitos | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Robustez | Nunca lançar exceção ao chamador; falha de voz vira ausência | `_reversa_sdd/domain.md#RN-01` | 🟢 |
| Desempenho | Vozes da mesma rodada invocadas em paralelo (via gateway invoke_many) | `_reversa_sdd/sdd/orquestrador-debate.md#7` | 🟡 |
| Rastreabilidade | 100% dos passos com evento emitido | `_reversa_sdd/sdd/orquestrador-debate.md#7` | 🟡 |
| Configurabilidade | Papéis, rodadas e vozes definíveis por sessão | `_reversa_sdd/sdd/orquestrador-debate.md#6` | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: debate completo produz veredito com participação
  Dado um conjunto de 4 vozes saudáveis e uma pergunta
  Quando o orquestrador roda 2 rodadas
  Então retorna um veredito agregado e a participação das 4 vozes como presentes

Cenário: voz cai e o debate não trava
  Dado que uma das vozes retorna status de falha na rodada 1
  Quando o orquestrador conduz o debate
  Então segue com as vozes restantes e marca a ausente com o motivo

Cenário: parada por limite de rodadas sem consenso
  Dado que as vozes não convergem
  Quando o número de rodadas atinge o limite
  Então o veredito final marca divergência persistente

Cenário: parada por consenso antecipado
  Dado que as vozes convergem antes do limite
  Quando o critério de consenso é satisfeito
  Então o debate encerra antes de gastar todas as rodadas

Cenário: nenhuma voz disponível
  Dado que todas as vozes retornam falha
  Quando o orquestrador roda o debate
  Então retorna veredito vazio explícito e participação indicando ninguém presente
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01..RF-04 | Must | Papéis, rodadas, proposta/crítica e veredito são o núcleo |
| RF-05 | Must | Sem critério de parada o debate não termina |
| RF-06 | Must | Degradação graciosa é princípio do produto |
| RF-07 | Must | Transparência de participação é requisito-âncora |
| RF-08 | Should | Eventos para persistência/UI; sink em memória no MVP |

## 9. Esclarecimentos

### Sessão 2026-06-01

- **Q:** Como medir consenso/discordância entre respostas de texto livre?
  **R:** **Papel juiz-LLM.** Uma voz no papel `juiz` recebe as respostas/críticas da rodada e declara, em **saída estruturada (JSON)**, se há consenso (e sobre o quê) e os pontos de conflito. Espelha o sintetizador/juiz do harness e lida com texto livre. Custa 1 chamada extra por rodada. (Fecha RN-03/RN-04 e RF-04/RF-05.)
- **Q:** Persistência agora via sink injetável ou esperar o memoria-sqlite?
  **R:** **Sink injetável agora.** Definir uma interface `EventSink` (`on_event(evento)`) injetada no orquestrador; no MVP usa `InMemorySink` (lista). Quando o `memoria-sqlite` existir, pluga-se um `SqliteSink` sem alterar o orquestrador. Desbloqueia esta feature sem esperar a 004. (Fecha RF-08.)

## 10. Lacunas

> Nenhuma lacuna pendente. As duas dúvidas foram resolvidas na Sessão 2026-06-01: juiz-LLM para consenso (saída JSON) e sink de eventos injetável (`InMemorySink` no MVP, `SqliteSink` depois).

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-requirements` | reversa |
