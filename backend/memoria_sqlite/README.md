# memoria_sqlite

Persistência e memória do debate em SQLite. Componente 4 do vertical slice
(feature `004-memoria-sqlite`). Implementa o `SqliteSink` que pluga no
`EventSink` do `orquestrador-debate` (feature 003) sem alterá-lo. Introduz o
banco de dados antes ausente no projeto.

## Esquema (6 tabelas)

`conversa` → `debate` → `evento` → `fonte`, mais `participacao` e `veredito`
(1:1 com `debate`). Todas as FKs com `ON DELETE CASCADE`. `fonte` fica vazia até
o `grounding-search` existir.

## Uso

```python
from memoria_sqlite import (
    init, criar_conversa, criar_debate, salvar_participacao,
    salvar_veredito, carregar_debate, listar_conversas, remover_conversa,
)
from memoria_sqlite.sink import SqliteSink
from orquestrador_debate import run_debate

db = init("chat_oracle.db")              # cria o esquema (idempotente)
conv = criar_conversa(db, "Sessão de Bruno", tags="engenharia")
deb = criar_debate(db, conv, "A ou B?", ["claude","deepseek","gemini","codex"],
                   {"juiz":"deepseek","sintetizador":"claude"}, rodadas_max=2)

sink = SqliteSink(db, deb)               # pluga no orquestrador
r = run_debate("A ou B?", ["claude","deepseek","gemini","codex"],
               {"juiz":"deepseek","sintetizador":"claude"}, 2, sink=sink)

salvar_participacao(db, deb, r.participacao)
salvar_veredito(db, deb, r.veredito)

debate = carregar_debate(db, deb)        # eventos ordenados + participação + veredito
```

## API de leitura

- `carregar_debate(db, debate_id)` → dict com `eventos` (ordenados por rodada),
  `participacao`, `veredito`.
- `listar_conversas(db, tag=None, desde=None)` → conversas filtradas.
- `remover_conversa(db, conversa_id)` → remove em cascata.

## Garantias

- `PRAGMA foreign_keys = ON` em toda conexão → cascata real (RN-03).
- Migração idempotente (`CREATE TABLE IF NOT EXISTS`), `PRAGMA user_version`.
- Modelo por evento → preserva a trilha de discordância (RN-02).

## Não-objetivos do MVP

- Banco cliente-servidor (só arquivo SQLite local).
- Criptografia em repouso; retenção/poda automática.
