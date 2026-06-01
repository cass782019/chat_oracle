# Roadmap: memoria-sqlite — persistência e memória do debate

> Identificador: `004-memoria-sqlite`
> Data: `2026-06-01`
> Requirements: `_reversa_forward/004-memoria-sqlite/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Implementar `backend/memoria_sqlite/` sobre o módulo `sqlite3` da stdlib. Um
`db.py` abre a conexão, ativa `PRAGMA foreign_keys = ON` e roda uma migração
idempotente (`CREATE TABLE IF NOT EXISTS`) com as 5 tabelas (Conversa, Debate,
Evento, Fonte, Participacao) e índices. Um `repo.py` concentra o acesso (DAO):
criar conversa/debate, inserir evento, salvar participação e veredito, carregar
debate completo (eventos ordenados por rodada), listar conversas e remover
conversa em cascata. Um `sink.py` expõe `SqliteSink`, que implementa o contrato
`EventSink.on_event` da feature 003 — ligado a um `debate_id` no construtor,
grava cada `Evento` do orquestrador na tabela Evento. Assim, basta injetar o
`SqliteSink` em `run_debate(...)` para a persistência real, **sem tocar no
engine**. Introduz o banco de dados que hoje é ausente no projeto.

## 2. Princípios aplicados

> `.reversa/principles.md` ausente — sem princípios formais a verificar.

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| n/a | — | n/a |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | `sqlite3` puro (stdlib) | Decisão do usuário; zero dependência, controle de PRAGMA/SQL | SQLModel; SQLAlchemy | 🟢 |
| D-02 | 5 tabelas completas com FKs desde o MVP | Decisão do usuário; preserva a trilha rica, evita migração futura | tabela achatada; 4 tabelas | 🟢 |
| D-03 | `PRAGMA foreign_keys = ON` por conexão + `ON DELETE CASCADE` nas FKs | Integridade referencial (RN-03); SQLite exige o pragma por conexão | confiar só no app | 🟢 |
| D-04 | Migração idempotente via `CREATE TABLE IF NOT EXISTS` em `schema.sql` | RN-04; simples e seguro a re-execução | ferramenta de migration | 🟢 |
| D-05 | `repo.py` como DAO único; SQL não espalhado pelo código | Organização sem ORM | SQL inline nos chamadores | 🟢 |
| D-06 | `SqliteSink(db, debate_id)` implementa `EventSink.on_event` | Pluga no orquestrador (feature 003) sem alterá-lo | reescrever o engine para gravar | 🟢 |
| D-07 | `Row factory` = `sqlite3.Row` para leitura por nome de coluna | Leitura limpa | tuplas posicionais | 🟡 |
| D-08 | Caminho do banco configurável (default `chat_oracle.db` no cwd) | Testes usam arquivo temporário/`:memory:` | caminho fixo | 🟢 |

## 4. Premissas

> Nenhuma premissa de `[DÚVIDA]` — requirements fechado em `/reversa-clarify`.

| Premissa | Origem | Risco se errada |
|----------|--------|-----------------|
| n/a | — | — |

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| memoria-sqlite | `_reversa_sdd/sdd/memoria-sqlite.md` | componente-novo | Introduz o banco (antes ausente) |
| (geral) | `_reversa_sdd/architecture.md#5` | delta-de-dados | Entidades antes efêmeras agora persistidas |
| orquestrador-debate | `backend/orquestrador_debate/eventsink.py` | contrato-consumido | `SqliteSink` implementa `EventSink` |
| export-metricas / frontend-react | `_reversa_sdd/sdd/*` | contrato-futuro | Consumirão `carregar_debate`/`listar_conversas` |

## 6. Delta no modelo de dados

- Resumo: **introduz o esquema SQLite** (5 tabelas + índices). Diff conceitual
  frente a "sem banco" (architecture.md#5). DDL completo no `data-delta.md`.
- Detalhe completo em: `_reversa_forward/004-memoria-sqlite/data-delta.md`

## 7. Delta de contratos externos

> Nenhum contrato externo (HTTP, fila, gRPC, GraphQL). O único "contrato" é a
> interface interna `EventSink` (feature 003), satisfeita pelo `SqliteSink`.
> Diretório `interfaces/` omitido.

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| n/a | — | — |

## 8. Plano de migração

1. Primeira execução: `db.init(path)` cria o arquivo e roda `schema.sql` (idempotente).
2. Sem dado legado a migrar (banco novo).
3. Versão do esquema registrada em `PRAGMA user_version` para evoluções futuras.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| FKs não aplicadas (pragma esquecido) | alto | médio | `PRAGMA foreign_keys=ON` ativado em toda conexão no `db.py` (D-03); teste de cascata |
| Escrita concorrente / arquivo bloqueado | médio | médio | Conexão com timeout; commit curto por evento; SQLite serializa |
| Conteúdo de evento muito grande | baixo | baixo | Coluna TEXT sem limite; não truncar |
| Acoplamento ao formato do Evento da feature 003 | médio | médio | Mapeamento isolado no `sink.py`; mudança no Evento toca só o sink |
| Banco ausente na 1ª execução | baixo | alto (esperado) | Migração cria o arquivo (RN-04) |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Testes dos 5 cenários Gherkin passando (banco em arquivo temporário)
- [ ] Teste de ponta a ponta: `run_debate` (feature 003) com `SqliteSink` → debate recuperável por `carregar_debate`

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-plan` | reversa |
