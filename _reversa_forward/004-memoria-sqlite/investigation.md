# Investigation: memoria-sqlite

> Feature `004-memoria-sqlite`. Data: 2026-06-01.

## 1. Problema técnico

Persistir a trilha do debate (eventos por rodada, participação, veredito) de
forma estruturada e recuperável, plugando no `EventSink` do orquestrador sem
acoplá-lo, e introduzindo o banco que hoje não existe.

## 2. Decisões herdadas do clarify

- **sqlite3 stdlib** (sem ORM): zero dependência; controle de `PRAGMA`.
- **5 tabelas completas** (Conversa, Debate, Evento, Fonte, Participacao) +
  `veredito` 1:1; FKs com `ON DELETE CASCADE`.

## 3. Particularidades do SQLite a observar

- **`PRAGMA foreign_keys = ON` é por conexão** e desligado por padrão — precisa
  ser ativado em toda conexão aberta (D-03), senão o cascade não funciona.
- `sqlite3.Row` como `row_factory` permite acesso por nome de coluna.
- `:memory:` e arquivos temporários servem aos testes (isolados, rápidos).
- `PRAGMA user_version` versiona o esquema sem tabela de migração.
- Concorrência: SQLite serializa escritas; usar `timeout` na conexão e commits
  curtos por evento.

## 4. Contrato a satisfazer (feature 003)

```python
class EventSink(Protocol):
    def on_event(self, evento: Evento) -> None: ...
```

`SqliteSink(db, debate_id)` implementa `on_event` inserindo o `Evento` na tabela
`evento` com o `debate_id` fixado. O orquestrador injeta o sink em `run_debate`.

## 5. Fluxo de uso ponta a ponta

```python
db = init("chat_oracle.db")
conv = criar_conversa(db, "Sessão de Bruno")
deb = criar_debate(db, conv, pergunta, vozes, papeis, rodadas_max)
sink = SqliteSink(db, deb)
resultado = run_debate(pergunta, vozes, papeis, rodadas_max, sink=sink)
salvar_participacao(db, deb, resultado.participacao)
salvar_veredito(db, deb, resultado.veredito)
# depois:
debate = carregar_debate(db, deb)   # eventos ordenados + participação + veredito
```

## 6. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| ORM (SQLModel) | menos SQL | dependência pesada | Descartada |
| Tabela achatada | rápido agora | migração futura dolorosa | Descartada |
| sqlite3 + DAO (repo.py) | sem dep, organizado | algum boilerplate | **Escolhida** |
| Veredito dentro de debate | menos tabelas | acopla veredito ao registro do debate | Descartada (tabela 1:1) |

## 7. Fontes

- `_reversa_sdd/sdd/memoria-sqlite.md`, `_reversa_sdd/architecture.md#5`,
  `_reversa_sdd/domain.md#5`, `_reversa_forward/003-orquestrador-debate/data-delta.md`.
- Documentação do módulo `sqlite3` (stdlib): `PRAGMA foreign_keys`, `row_factory`.
