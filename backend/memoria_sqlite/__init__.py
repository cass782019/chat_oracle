"""memoria_sqlite — persistência e memória do debate (feature 004).

Banco SQLite local em 6 tabelas (conversa, debate, evento, fonte, participacao,
veredito). Expõe um SqliteSink que satisfaz o EventSink do orquestrador-debate.

API:
    init(path) -> Connection
    criar_conversa, criar_debate, inserir_evento, salvar_participacao,
    salvar_veredito, carregar_debate, listar_conversas, remover_conversa
    SqliteSink(db, debate_id)
"""

from __future__ import annotations

from .db import init
from .repo import (
    carregar_debate,
    criar_conversa,
    criar_debate,
    inserir_evento,
    listar_conversas,
    remover_conversa,
    salvar_participacao,
    salvar_veredito,
)
from .sink import SqliteSink

__all__ = [
    "init",
    "criar_conversa",
    "criar_debate",
    "inserir_evento",
    "salvar_participacao",
    "salvar_veredito",
    "carregar_debate",
    "listar_conversas",
    "remover_conversa",
    "SqliteSink",
]
