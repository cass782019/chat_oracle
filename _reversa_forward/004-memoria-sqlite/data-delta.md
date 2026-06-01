# Data-Delta: memoria-sqlite

> Feature `004-memoria-sqlite`. Data: 2026-06-01.
> Diff sobre `_reversa_sdd/architecture.md#5` (estado atual: **sem banco**).

## Resumo

Esta feature **introduz o banco de dados**. Antes (proxyclaude + harness) tudo
era efêmero. Agora a trilha do debate é persistida em SQLite, em 5 tabelas com
chaves estrangeiras e índices.

## DDL completo (schema.sql)

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS conversa (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT NOT NULL,
    tags        TEXT,                 -- lista separada por vírgula (MVP)
    criado_em   TEXT NOT NULL         -- ISO 8601
);

CREATE TABLE IF NOT EXISTS debate (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    conversa_id     INTEGER NOT NULL,
    pergunta        TEXT NOT NULL,
    vozes           TEXT,             -- JSON: lista de vozes
    papeis          TEXT,             -- JSON: mapa papel->voz
    rodadas_max     INTEGER,
    criado_em       TEXT NOT NULL,
    FOREIGN KEY (conversa_id) REFERENCES conversa(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evento (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    debate_id   INTEGER NOT NULL,
    rodada      INTEGER NOT NULL,
    voz         TEXT,                 -- NULL para eventos do orquestrador
    tipo        TEXT NOT NULL,        -- proposta|critica|juiz|veredito|ausencia
    conteudo    TEXT NOT NULL,
    status_voz  TEXT,
    criado_em   TEXT NOT NULL,
    FOREIGN KEY (debate_id) REFERENCES debate(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS fonte (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    evento_id   INTEGER NOT NULL,
    query       TEXT,
    url         TEXT,
    data_acesso TEXT,
    tipo_fonte  TEXT,
    impacto     TEXT,
    FOREIGN KEY (evento_id) REFERENCES evento(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS participacao (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    debate_id       INTEGER NOT NULL,
    voz             TEXT NOT NULL,
    presente        INTEGER NOT NULL, -- 0/1
    ultimo_status   TEXT,
    motivo          TEXT,
    FOREIGN KEY (debate_id) REFERENCES debate(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS veredito (
    debate_id   INTEGER PRIMARY KEY,
    texto       TEXT,
    consenso    INTEGER NOT NULL,     -- 0/1
    conflitos   TEXT,                 -- JSON
    FOREIGN KEY (debate_id) REFERENCES debate(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS ix_debate_conversa ON debate(conversa_id);
CREATE INDEX IF NOT EXISTS ix_evento_debate   ON evento(debate_id, rodada);
CREATE INDEX IF NOT EXISTS ix_part_debate      ON participacao(debate_id);
CREATE INDEX IF NOT EXISTS ix_conversa_data    ON conversa(criado_em);
```

> Nota: `veredito` é 1:1 com `debate` (PK = debate_id). A spec listava 5
> entidades centrais; adicionamos `veredito` como tabela própria (1:1) para não
> achatar o veredito dentro de `debate`. **Fonte** existe mas fica **vazia** até
> o `grounding-search` (feature futura) produzir buscas.

## Mapeamento Evento (feature 003) → tabela evento

| Campo do `Evento` (orquestrador) | Coluna |
|----------------------------------|--------|
| rodada | rodada |
| tipo (TipoEvento) | tipo |
| conteudo | conteudo |
| voz | voz |
| status_voz | status_voz |
| (debate corrente do SqliteSink) | debate_id |

## Novos campos / migrações

- Migração inicial: criação das 6 tabelas + índices (idempotente).
- `PRAGMA user_version` registra a versão do esquema (começa em 1).
- Sem dado legado a migrar.

## Campos removidos

n/a (banco novo).
