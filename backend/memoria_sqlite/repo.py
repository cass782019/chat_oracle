"""DAO do memoria-sqlite — todo o SQL vive aqui (decisão D-05).

Funções recebem a conexão sqlite3 como primeiro argumento. Serializa
vozes/papeis/conflitos como JSON. Timestamps em ISO 8601 UTC.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import List, Optional


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat()


# ─── Escrita ────────────────────────────────────────────────────────────────

def criar_conversa(db: sqlite3.Connection, titulo: str, tags: Optional[str] = None) -> int:
    cur = db.execute(
        "INSERT INTO conversa (titulo, tags, criado_em) VALUES (?, ?, ?)",
        (titulo, tags, _agora()),
    )
    db.commit()
    return cur.lastrowid


def criar_debate(
    db: sqlite3.Connection,
    conversa_id: int,
    pergunta: str,
    vozes: list,
    papeis: dict,
    rodadas_max: int,
) -> int:
    cur = db.execute(
        "INSERT INTO debate (conversa_id, pergunta, vozes, papeis, rodadas_max, criado_em) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            conversa_id,
            pergunta,
            json.dumps(list(vozes), ensure_ascii=False),
            json.dumps(papeis or {}, ensure_ascii=False),
            rodadas_max,
            _agora(),
        ),
    )
    db.commit()
    return cur.lastrowid


def inserir_evento(
    db: sqlite3.Connection,
    debate_id: int,
    rodada: int,
    tipo: str,
    conteudo: str,
    voz: Optional[str] = None,
    status_voz: Optional[str] = None,
) -> int:
    cur = db.execute(
        "INSERT INTO evento (debate_id, rodada, voz, tipo, conteudo, status_voz, criado_em) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (debate_id, rodada, voz, tipo, conteudo, status_voz, _agora()),
    )
    db.commit()
    return cur.lastrowid


def salvar_participacao(db: sqlite3.Connection, debate_id: int, participacao: List) -> None:
    for p in participacao:
        db.execute(
            "INSERT INTO participacao (debate_id, voz, presente, ultimo_status, motivo) "
            "VALUES (?, ?, ?, ?, ?)",
            (debate_id, p.voz, 1 if p.presente else 0, p.ultimo_status, p.motivo),
        )
    db.commit()


def salvar_veredito(db: sqlite3.Connection, debate_id: int, veredito) -> None:
    db.execute(
        "INSERT OR REPLACE INTO veredito (debate_id, texto, consenso, conflitos) "
        "VALUES (?, ?, ?, ?)",
        (
            debate_id,
            veredito.texto,
            1 if veredito.consenso else 0,
            json.dumps(veredito.conflitos or [], ensure_ascii=False),
        ),
    )
    db.commit()


# ─── Leitura ────────────────────────────────────────────────────────────────

def carregar_debate(db: sqlite3.Connection, debate_id: int) -> Optional[dict]:
    deb = db.execute("SELECT * FROM debate WHERE id = ?", (debate_id,)).fetchone()
    if deb is None:
        return None
    eventos = db.execute(
        "SELECT * FROM evento WHERE debate_id = ? ORDER BY rodada, id", (debate_id,)
    ).fetchall()
    participacao = db.execute(
        "SELECT * FROM participacao WHERE debate_id = ?", (debate_id,)
    ).fetchall()
    veredito = db.execute(
        "SELECT * FROM veredito WHERE debate_id = ?", (debate_id,)
    ).fetchone()
    return {
        "id": deb["id"],
        "pergunta": deb["pergunta"],
        "vozes": json.loads(deb["vozes"] or "[]"),
        "papeis": json.loads(deb["papeis"] or "{}"),
        "rodadas_max": deb["rodadas_max"],
        "eventos": [dict(e) for e in eventos],
        "participacao": [dict(p) for p in participacao],
        "veredito": dict(veredito) if veredito else None,
    }


def listar_conversas(
    db: sqlite3.Connection, tag: Optional[str] = None, desde: Optional[str] = None
) -> List[dict]:
    sql = "SELECT * FROM conversa WHERE 1=1"
    args: list = []
    if tag:
        sql += " AND tags LIKE ?"
        args.append(f"%{tag}%")
    if desde:
        sql += " AND criado_em >= ?"
        args.append(desde)
    sql += " ORDER BY criado_em DESC"
    return [dict(r) for r in db.execute(sql, args).fetchall()]


def remover_conversa(db: sqlite3.Connection, conversa_id: int) -> None:
    db.execute("DELETE FROM conversa WHERE id = ?", (conversa_id,))
    db.commit()
