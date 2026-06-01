-- Esquema do memoria-sqlite (feature 004). Idempotente.
-- PRAGMA foreign_keys é ativado por conexão no db.py (é per-connection no SQLite).

CREATE TABLE IF NOT EXISTS conversa (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT NOT NULL,
    tags        TEXT,
    criado_em   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS debate (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    conversa_id     INTEGER NOT NULL,
    pergunta        TEXT NOT NULL,
    vozes           TEXT,
    papeis          TEXT,
    rodadas_max     INTEGER,
    criado_em       TEXT NOT NULL,
    FOREIGN KEY (conversa_id) REFERENCES conversa(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evento (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    debate_id   INTEGER NOT NULL,
    rodada      INTEGER NOT NULL,
    voz         TEXT,
    tipo        TEXT NOT NULL,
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
    presente        INTEGER NOT NULL,
    ultimo_status   TEXT,
    motivo          TEXT,
    FOREIGN KEY (debate_id) REFERENCES debate(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS veredito (
    debate_id   INTEGER PRIMARY KEY,
    texto       TEXT,
    consenso    INTEGER NOT NULL,
    conflitos   TEXT,
    FOREIGN KEY (debate_id) REFERENCES debate(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS ix_debate_conversa ON debate(conversa_id);
CREATE INDEX IF NOT EXISTS ix_evento_debate   ON evento(debate_id, rodada);
CREATE INDEX IF NOT EXISTS ix_part_debate     ON participacao(debate_id);
CREATE INDEX IF NOT EXISTS ix_conversa_data   ON conversa(criado_em);
