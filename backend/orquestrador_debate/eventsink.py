"""Sink de eventos injetável (decisão D-04).

O orquestrador emite cada passo do debate como Evento para um EventSink. No MVP
usa-se InMemorySink; na feature 004 (memoria-sqlite) um SqliteSink implementa o
mesmo protocolo sem alterar o engine.
"""

from __future__ import annotations

from typing import List, Protocol, runtime_checkable

from .models import Evento


@runtime_checkable
class EventSink(Protocol):
    def on_event(self, evento: Evento) -> None:
        ...


class InMemorySink:
    """Acumula eventos numa lista (MVP)."""

    def __init__(self) -> None:
        self.eventos: List[Evento] = []

    def on_event(self, evento: Evento) -> None:
        self.eventos.append(evento)
