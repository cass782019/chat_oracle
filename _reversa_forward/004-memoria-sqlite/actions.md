# Actions: memoria-sqlite

> Identificador: `004-memoria-sqlite`
> Data: `2026-06-01`
> Roadmap: `_reversa_forward/004-memoria-sqlite/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 12 |
| Paralelizáveis (`[//]`) | 3 |
| Maior cadeia de dependência | 8 (T001→T002→T003→T004→T006→T007→T009→T010) |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Criar o pacote `backend/memoria_sqlite/` com `__init__.py` inicial | - | - | `backend/memoria_sqlite/__init__.py` | 🟢 | `[X]` |
| T002 | Escrever `schema.sql`: DDL das 6 tabelas (conversa, debate, evento, fonte, participacao, veredito) com FKs ON DELETE CASCADE e índices | T001 | - | `backend/memoria_sqlite/schema.sql` | 🟢 | `[X]` |
| T003 | Implementar `db.py`: `init(path)` abre conexão, `PRAGMA foreign_keys=ON`, `row_factory=sqlite3.Row`, roda `schema.sql` idempotente, seta `PRAGMA user_version=1` | T002 | - | `backend/memoria_sqlite/db.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T004 | Escrever os testes dos 5 cenários Gherkin com banco `:memory:`/temp: persistir via sink, recuperar, cascata, migração idempotente, participação+veredito | T003 | `[//]` | `backend/tests/test_memoria_sqlite.py` | 🟢 | `[X]` |

## Fase 3, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T005 | Implementar no `repo.py`: `criar_conversa`, `criar_debate` (serializa vozes/papeis em JSON) | T003 | - | `backend/memoria_sqlite/repo.py` | 🟢 | `[X]` |
| T006 | Implementar no `repo.py`: `inserir_evento`, `salvar_participacao`, `salvar_veredito` (conflitos em JSON) | T005 | - | `backend/memoria_sqlite/repo.py` | 🟢 | `[X]` |
| T007 | Implementar no `repo.py`: `carregar_debate` (eventos ordenados por rodada + participação + veredito), `listar_conversas` (filtro data/tag), `remover_conversa` | T006 | - | `backend/memoria_sqlite/repo.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T008 | Implementar `sink.py`: `SqliteSink(db, debate_id)` que implementa `EventSink.on_event` mapeando o `Evento` do orquestrador para `inserir_evento` | T006 | - | `backend/memoria_sqlite/sink.py` | 🟢 | `[X]` |
| T009 | Expor a API no `__init__.py`: reexportar `init` e as funções do `repo` + `SqliteSink` | T007, T008 | - | `backend/memoria_sqlite/__init__.py` | 🟢 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T010 | Teste de integração ponta a ponta: `run_debate` (vozes fake) + `SqliteSink`; depois `carregar_debate` recupera eventos/participação/veredito | T009 | - | `backend/tests/test_memoria_sqlite.py` | 🟢 | `[X]` |
| T011 | Rodar a suíte e garantir todos os cenários verdes; ajustar repo/sink se algum falhar | T010 | - | `backend/tests/test_memoria_sqlite.py` | 🟢 | `[X]` |
| T012 | README do módulo: esquema, uso do SqliteSink, API de leitura, integração com o orquestrador | - | `[//]` | `backend/memoria_sqlite/README.md` | 🟢 | `[X]` |

## Notas de execução

<!-- Reservado para /reversa-coding registrar avisos durante a execução. -->

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-to-do` | reversa |
