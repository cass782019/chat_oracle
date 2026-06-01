"""Sinks de streaming da API.

QueueSink empurra cada Evento do debate para uma fila (consumida pelo gerador
SSE). FanoutSink encaminha o mesmo evento a vários sinks (ex.: Queue + Sqlite),
transmitindo e persistindo no mesmo fluxo. Ambos satisfazem o EventSink da
feature 003 (duck typing: basta ter on_event).
"""

from __future__ import annotations

import queue
from typing import List

SENTINELA = object()  # marca o fim do stream


class QueueSink:
    """EventSink que publica eventos numa queue.Queue."""

    def __init__(self) -> None:
        self.fila: "queue.Queue" = queue.Queue()

    def on_event(self, evento) -> None:
        self.fila.put(evento)

    def encerrar(self) -> None:
        self.fila.put(SENTINELA)


class FanoutSink:
    """EventSink que encaminha cada evento a vários sinks."""

    def __init__(self, sinks: List) -> None:
        self.sinks = sinks

    def on_event(self, evento) -> None:
        for s in self.sinks:
            try:
                s.on_event(evento)
            except Exception:
                # um sink com problema não derruba os demais (princípio RN-01)
                pass
