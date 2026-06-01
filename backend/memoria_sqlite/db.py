"""Conexão e migração do memoria-sqlite.

init(path) abre a conexão, ativa PRAGMA foreign_keys (per-connection no SQLite),
usa sqlite3.Row e roda a migração idempotente do schema.sql.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Union

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"
SCHEMA_VERSION = 1


def init(path: Union[str, Path] = "chat_oracle.db") -> sqlite3.Connection:
    """Abre/cria o banco e garante o esquema. Idempotente."""
    conn = sqlite3.connect(str(path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.execute("PRAGMA foreign_keys = ON")  # executescript pode resetar a transação
    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    conn.commit()
    return conn
