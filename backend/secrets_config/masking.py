"""Mascaramento central de segredos em log (RF-03, RN-04 do domain.md).

Um logging.Filter que conhece os valores sensíveis resolvidos e os redige em
qualquer LogRecord antes da emissão, de forma que nenhuma chave apareça em log
por descuido de chamada (decisão D-05 do roadmap).
"""

from __future__ import annotations

import logging
from typing import Set


def mask_value(value: str) -> str:
    """Devolve a forma mascarada de um segredo (ex.: 'sk-***…cd')."""
    if value is None:
        return ""
    if len(value) <= 6:
        return "***"
    return f"{value[:3]}***…{value[-2:]}"


class SecretMasker(logging.Filter):
    """Filter de logging que substitui valores sensíveis pela forma mascarada."""

    def __init__(self) -> None:
        super().__init__()
        self._secrets: Set[str] = set()

    def register(self, secret: str) -> None:
        if secret:
            self._secrets.add(secret)

    def clear(self) -> None:
        self._secrets.clear()

    def _redact(self, text: str) -> str:
        for secret in self._secrets:
            if secret and secret in text:
                text = text.replace(secret, mask_value(secret))
        return text

    def filter(self, record: logging.LogRecord) -> bool:
        if not self._secrets:
            return True
        if isinstance(record.msg, str):
            record.msg = self._redact(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    k: (self._redact(v) if isinstance(v, str) else v)
                    for k, v in record.args.items()
                }
            else:
                record.args = tuple(
                    self._redact(a) if isinstance(a, str) else a
                    for a in record.args
                )
        return True


# Masker compartilhado pelo módulo: registrado uma vez no root logger.
_shared_masker = SecretMasker()
_installed = False


def shared_masker() -> SecretMasker:
    return _shared_masker


def install_on_root() -> None:
    """Instala o masker compartilhado no root logger (idempotente)."""
    global _installed
    if _installed:
        return
    logging.getLogger().addFilter(_shared_masker)
    _installed = True
