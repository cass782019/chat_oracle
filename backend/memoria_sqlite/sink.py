"""SqliteSink — implementa o EventSink do orquestrador-debate (feature 003).

Recebe a conexão e o debate_id; cada Evento emitido pelo orquestrador é gravado
na tabela evento via repo.inserir_evento. Pluga em run_debate(..., sink=...) sem
qualquer alteração no engine.
"""

from __future__ import annotations

import sqlite3

from . import repo


def _tipo_str(tipo) -> str:
    return tipo.value if hasattr(tipo, "value") else str(tipo)


class SqliteSink:
    """EventSink que persiste eventos do debate em SQLite."""

    def __init__(self, db: sqlite3.Connection, debate_id: int):
        self.db = db
        self.debate_id = debate_id

    def on_event(self, evento) -> None:
        repo.inserir_evento(
            self.db,
            self.debate_id,
            rodada=evento.rodada,
            tipo=_tipo_str(evento.tipo),
            conteudo=evento.conteudo,
            voz=evento.voz,
            status_voz=evento.status_voz,
        )
