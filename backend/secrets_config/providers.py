"""Provedores de segredos e a cadeia de precedência (RN-08 do domain.md).

Precedência (decisão D-02/D-03 do roadmap):
    1. variável de ambiente
    2. arquivo ~/.claude/.adversarial.env (reaproveitado do harness)
    3. config externa do harness

Cada provedor implementa get(chave) -> Optional[str] e expõe sua Origem. Um erro
de IO inesperado num provedor propaga como exceção, que o resolver captura e
trata como erro_fonte, seguindo para o próximo provedor.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Protocol

from .dotenv_parser import parse_file
from .models import Origem

DEFAULT_ENV_FILE = Path.home() / ".claude" / ".adversarial.env"


class Provider(Protocol):
    origem: Origem

    def get(self, chave: str) -> Optional[str]:
        ...


class EnvProvider:
    """Resolve a partir das variáveis de ambiente do processo."""

    origem = Origem.AMBIENTE

    def get(self, chave: str) -> Optional[str]:
        return os.environ.get(chave)


class FileProvider:
    """Resolve a partir de um arquivo .env fora do repositório.

    Faz o parse sob demanda e cacheia. Linha malformada é ignorada com aviso
    pelo parser; ausência do arquivo devolve None para qualquer chave.
    """

    origem = Origem.ARQUIVO

    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = Path(path) if path is not None else DEFAULT_ENV_FILE
        self._cache: Optional[dict] = None

    def _load(self) -> dict:
        if self._cache is None:
            self._cache = parse_file(self.path)
        return self._cache

    def reload(self) -> None:
        self._cache = None

    def get(self, chave: str) -> Optional[str]:
        return self._load().get(chave)


class ExternalConfigProvider:
    """Config externa do harness (slot de menor precedência).

    No MVP lê um arquivo .env adicional opcional (ex.: outra origem do harness).
    Sem caminho configurado, é um no-op que devolve None.
    """

    origem = Origem.CONFIG_EXTERNA

    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = Path(path) if path is not None else None
        self._cache: Optional[dict] = None

    def _load(self) -> dict:
        if self.path is None:
            return {}
        if self._cache is None:
            self._cache = parse_file(self.path)
        return self._cache

    def reload(self) -> None:
        self._cache = None

    def get(self, chave: str) -> Optional[str]:
        return self._load().get(chave)
