"""Orquestração da API: roda o debate numa thread e transmite via SSE.

run_debate é síncrono e bloqueante; roda numa thread (lição RN-13 do proxyclaude)
com um FanoutSink(QueueSink + SqliteSink). O gerador SSE drena a fila do
QueueSink até o sentinela. A conexão SQLite do debate é criada DENTRO da thread
(sqlite3 não compartilha conexão entre threads).
"""

from __future__ import annotations

import json
import os
import sys
import threading
from pathlib import Path
from typing import Iterator

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import memoria_sqlite as mem  # noqa: E402
from memoria_sqlite.sink import SqliteSink  # noqa: E402
from orquestrador_debate import run_debate  # noqa: E402

from .sinks import SENTINELA, FanoutSink, QueueSink  # noqa: E402


def db_path() -> str:
    return os.environ.get("CHAT_ORACLE_DB", "chat_oracle.db")


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _evento_dict(ev) -> dict:
    tipo = ev.tipo.value if hasattr(ev.tipo, "value") else str(ev.tipo)
    return {
        "rodada": ev.rodada,
        "tipo": tipo,
        "voz": ev.voz,
        "conteudo": ev.conteudo,
        "status_voz": ev.status_voz,
    }


def stream_debate(req) -> Iterator[str]:
    """Gera frames SSE para um debate. `req` tem pergunta/vozes/papeis/rodadas_max."""
    qs = QueueSink()

    def worker():
        try:
            conn = mem.init(db_path())
            conv = req.conversa_id or mem.criar_conversa(conn, req.titulo or req.pergunta[:60])
            deb = mem.criar_debate(conn, conv, req.pergunta, req.vozes, req.papeis, req.rodadas_max)
            qs.fila.put({"_ctrl": "iniciado", "debate_id": deb, "conversa_id": conv})
            fan = FanoutSink([qs, SqliteSink(conn, deb)])
            resultado = run_debate(req.pergunta, req.vozes, req.papeis, req.rodadas_max, sink=fan)
            mem.salvar_participacao(conn, deb, resultado.participacao)
            mem.salvar_veredito(conn, deb, resultado.veredito)
            qs.fila.put({
                "_ctrl": "veredito",
                "debate_id": deb,
                "texto": resultado.veredito.texto,
                "consenso": resultado.veredito.consenso,
                "conflitos": resultado.veredito.conflitos,
                "participacao": [
                    {"voz": p.voz, "presente": p.presente, "motivo": p.motivo}
                    for p in resultado.participacao
                ],
            })
            conn.close()
        except Exception as exc:  # erro vira frame, não derruba o processo
            qs.fila.put({"_ctrl": "erro", "detalhe": str(exc)})
        finally:
            qs.encerrar()

    threading.Thread(target=worker, daemon=True).start()

    while True:
        item = qs.fila.get()
        if item is SENTINELA:
            yield _sse("fim", {})
            break
        if isinstance(item, dict) and "_ctrl" in item:
            ctrl = item.pop("_ctrl")
            nome = {"iniciado": "debate_iniciado", "veredito": "veredito", "erro": "erro"}[ctrl]
            yield _sse(nome, item)
        else:
            yield _sse("evento", _evento_dict(item))


def carregar(debate_id: int):
    conn = mem.init(db_path())
    try:
        return mem.carregar_debate(conn, debate_id)
    finally:
        conn.close()


def listar(tag=None, desde=None):
    conn = mem.init(db_path())
    try:
        return mem.listar_conversas(conn, tag=tag, desde=desde)
    finally:
        conn.close()
