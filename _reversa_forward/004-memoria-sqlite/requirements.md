# Requirements: memoria-sqlite — persistência e memória do debate

> Identificador: `004-memoria-sqlite`
> Data: `2026-06-01`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Camada de persistência em SQLite que guarda conversas, debates, eventos por
rodada, fontes, vereditos e participação por voz, permitindo memória contextual,
recuperação de execuções e base para export e UI. Implementa um **`SqliteSink`**
que satisfaz a interface `EventSink` do `orquestrador-debate` (feature 003),
plugando a persistência real **sem alterar o engine**. Introduz o banco de dados
que hoje é ausente no projeto.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/memoria-sqlite.md#6` | RF-01..RF-08 (persistir, recuperar, integridade) | 🟢 |
| `_reversa_sdd/architecture.md#5` | ERD: entidades efêmeras hoje; memoria-sqlite cria o banco ausente | 🟢 |
| `_reversa_sdd/domain.md#5` | Lacuna: sem banco hoje; trilha por evento preserva discordância | 🟢 |
| `_reversa_forward/003-orquestrador-debate/data-delta.md` | `Evento`, `Participacao`, `Veredito` a mapear; interface `EventSink` | 🟢 |
| `backend/orquestrador_debate/eventsink.py` (feature 003) | `EventSink.on_event(evento)` — contrato a satisfazer | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| orquestrador-debate (produtor) | Persistir cada passo do debate | Injeta `SqliteSink` em `run_debate`; eventos gravam no banco |
| Bruno (engenheiro) | Retomar um debate anterior | Abre uma conversa antiga e revê todas as rodadas |
| Caio/export-metricas (consumidor) | Ler a trilha estruturada | `carregar_debate(id)` devolve eventos ordenados por rodada |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O banco é um arquivo SQLite local; sem cliente-servidor no MVP. 🟢
   - Tipo: nova (introduz o banco ausente)
2. **RN-02:** O modelo é **por evento** (uma linha por proposta/crítica/juiz/veredito/ausência), preservando a trilha de discordância. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#5`
   - Tipo: nova
3. **RN-03:** Integridade referencial com chaves estrangeiras; remover uma conversa remove seus debates e eventos dependentes. 🟢
   - Tipo: nova
4. **RN-04:** A migração inicial é idempotente: criar o arquivo e as tabelas na primeira execução, sem erro em execuções seguintes. 🟢
   - Tipo: nova
5. **RN-05:** O `SqliteSink` satisfaz `EventSink.on_event` sem exigir mudança no `orquestrador-debate`. 🟢
   - Origem no legado: feature 003 (`eventsink.py`)
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve criar o esquema (Conversa, Debate, Evento, Fonte, Participacao) com FKs e índices na primeira execução, de forma idempotente | Must | Rodar duas vezes não gera erro; tabelas existem | 🟢 |
| RF-02 | O sistema deve oferecer um `SqliteSink` que implementa `on_event(evento)` gravando o evento no debate corrente | Must | Eventos emitidos pelo orquestrador aparecem na tabela Evento | 🟢 |
| RF-03 | O sistema deve persistir um Debate (pergunta, parâmetros) ligado a uma Conversa | Must | Debate recuperado traz pergunta e parâmetros | 🟢 |
| RF-04 | O sistema deve persistir a participação por voz (status, motivo) ao fim do debate | Must | Consulta retorna presentes e ausentes com motivo | 🟢 |
| RF-05 | O sistema deve persistir o veredito (texto, consenso, conflitos) do debate | Must | Veredito recuperado bate com o emitido | 🟢 |
| RF-06 | O sistema deve recuperar um debate completo com eventos ordenados por rodada | Must | `carregar_debate(id)` devolve eventos na ordem original | 🟢 |
| RF-07 | O sistema deve listar conversas/debates por filtro de data e tag | Should | Filtro por tag retorna só os marcados | 🟡 |
| RF-08 | O sistema deve manter integridade referencial (cascata ao remover conversa) | Must | Remover conversa remove debates e eventos dependentes | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Gravação de evento < 20ms | `_reversa_sdd/sdd/memoria-sqlite.md#3` | 🟡 |
| Integridade | `PRAGMA foreign_keys = ON`; sem registros órfãos | RN-03 | 🟢 |
| Durabilidade | Commit por evento ou por debate concluído; sem perda em fechamento normal | `_reversa_sdd/sdd/memoria-sqlite.md#7` | 🟡 |
| Portabilidade | Arquivo único SQLite; cópia simples para backup | `_reversa_sdd/sdd/memoria-sqlite.md#15` | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: persistir um debate inteiro via SqliteSink
  Dado um banco recém-criado e um SqliteSink ligado a um debate
  Quando o orquestrador emite proposta, crítica, juiz e veredito
  Então a tabela Evento contém os passos na ordem das rodadas

Cenário: recuperar um debate
  Dado um debate persistido
  Quando carregar_debate(id) é chamado
  Então retorna pergunta, eventos ordenados, participação e veredito

Cenário: integridade referencial em cascata
  Dado uma conversa com debates e eventos
  Quando a conversa é removida
  Então seus debates e eventos também são removidos

Cenário: migração idempotente
  Dado um arquivo de banco já criado
  Quando a inicialização roda de novo
  Então nenhum erro ocorre e as tabelas permanecem

Cenário: participação e veredito persistem
  Dado um debate em que uma voz ficou ausente
  Quando o debate termina e é salvo
  Então a participação registra a ausência com motivo e o veredito é recuperável
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01, RF-02 | Must | Esquema + SqliteSink são o núcleo |
| RF-03..RF-06 | Must | Persistir e recuperar a trilha é o valor central |
| RF-08 | Must | Integridade evita lixo órfão |
| RF-07 | Should | Filtros melhoram a navegação, negociável |

## 9. Esclarecimentos

### Sessão 2026-06-01

- **Q:** Camada de acesso: `sqlite3` puro (stdlib) ou ORM?
  **R:** **`sqlite3` puro (stdlib).** Zero dependência nova, controle total do SQL e do `PRAGMA foreign_keys`, alinhado ao espírito leve do projeto. (Fecha RNF de portabilidade/integridade.)
- **Q:** Esquema achatado ou 5 tabelas completas no MVP?
  **R:** **5 tabelas completas** — Conversa, Debate, Evento, Fonte, Participacao com FKs desde já (como na spec). Persiste a trilha rica que o público de pesquisa precisa e evita migração dolorosa depois. A tabela **Fonte** pode ficar vazia até o `grounding-search` existir. (Fecha RF-01 e RN-02.)

## 10. Lacunas

> Nenhuma lacuna pendente. Decidido: `sqlite3` stdlib + 5 tabelas completas (Fonte vazia até o grounding existir).

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-requirements` | reversa |
