"""Adaptador da voz Codex via CLI em modo não-interativo.

Comando confirmado (codex --help): `codex exec "<prompt>"` (subcomando exec roda
não-interativo). Captura stdout utf-8, sem shell (D-05).
"""

from __future__ import annotations

import subprocess
from typing import Optional, Tuple

from .base import AdapterError, VoiceAdapter
from .models import StatusVoz, Voz


class CodexAdapter(VoiceAdapter):
    voz = Voz.CODEX

    def __init__(self, comando: str = "codex"):
        self.comando = comando

    def call(self, prompt: str, params: Optional[dict] = None) -> Tuple[str, int]:
        params = params or {}
        args = [self.comando, "exec", prompt]
        try:
            proc = subprocess.run(
                args,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=params.get("cli_timeout", 170),
            )
        except FileNotFoundError:
            raise AdapterError(StatusVoz.SEM_AUTH, "codex CLI nao encontrado")
        except subprocess.TimeoutExpired:
            raise AdapterError(StatusVoz.TIMEOUT, "codex CLI timeout")

        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").lower()
        if proc.returncode == 0 and out:
            return out, 0
        if "auth" in err or "login" in err or "unauthorized" in err:
            raise AdapterError(StatusVoz.SEM_AUTH, "codex sem credencial")
        if "quota" in err or "rate" in err or "limit" in err:
            raise AdapterError(StatusVoz.SEM_QUOTA, "codex quota")
        raise AdapterError(StatusVoz.ERRO_API, f"codex rc={proc.returncode}")
