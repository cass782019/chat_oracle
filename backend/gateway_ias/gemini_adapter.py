"""Adaptador da voz Gemini via CLI em modo não-interativo.

Comando confirmado (gemini --help): `gemini -p "<prompt>" --approval-mode plan
-o text`. O modo `plan` é read-only (não executa tools). Captura stdout utf-8,
sem shell (D-04).
"""

from __future__ import annotations

import subprocess
from typing import Optional, Tuple

from .base import AdapterError, VoiceAdapter
from .models import StatusVoz, Voz


class GeminiAdapter(VoiceAdapter):
    voz = Voz.GEMINI

    def __init__(self, comando: str = "gemini"):
        self.comando = comando

    def call(self, prompt: str, params: Optional[dict] = None) -> Tuple[str, int]:
        params = params or {}
        args = [self.comando, "-p", prompt, "--approval-mode", "plan", "-o", "text"]
        if params.get("model"):
            args += ["-m", params["model"]]
        try:
            proc = subprocess.run(
                args,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=params.get("cli_timeout", 170),
            )
        except FileNotFoundError:
            raise AdapterError(StatusVoz.SEM_AUTH, "gemini CLI nao encontrado")
        except subprocess.TimeoutExpired:
            raise AdapterError(StatusVoz.TIMEOUT, "gemini CLI timeout")

        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").lower()
        if proc.returncode == 0 and out:
            return out, 0
        if "auth" in err or "login" in err or "unauthorized" in err:
            raise AdapterError(StatusVoz.SEM_AUTH, "gemini sem credencial")
        if "quota" in err or "rate" in err or "limit" in err:
            raise AdapterError(StatusVoz.SEM_QUOTA, "gemini quota")
        raise AdapterError(StatusVoz.ERRO_API, f"gemini rc={proc.returncode}")
