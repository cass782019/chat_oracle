"""Adaptador da voz Claude via proxyclaude (HTTP OpenAI-compat).

Contrato em _reversa_forward/002-gateway-ias/interfaces/proxyclaude-http.md.
O proxyclaude NÃO é modificado.
"""

from __future__ import annotations

import os
from typing import Optional, Tuple

from .base import AdapterError, VoiceAdapter
from .models import StatusVoz, Voz

DEFAULT_PROXY_URL = "http://localhost:8000/v1"
DEFAULT_MODEL = "claude-opus-4-6"


class ClaudeAdapter(VoiceAdapter):
    voz = Voz.CLAUDE

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = (base_url or os.environ.get("CLAUDE_PROXY_URL", DEFAULT_PROXY_URL)).rstrip("/")
        self.model = model or DEFAULT_MODEL

    def call(self, prompt: str, params: Optional[dict] = None) -> Tuple[str, int]:
        import requests  # import tardio: dependência só quando a voz é usada

        params = params or {}
        payload = {
            "model": params.get("model", self.model),
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        try:
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=params.get("http_timeout", 170),
            )
        except requests.exceptions.RequestException as exc:
            # proxy offline / rede: transitório
            raise AdapterError(StatusVoz.ERRO_API, str(exc), transient=True)

        if resp.status_code == 200:
            data = resp.json()
            texto = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            tokens = (data.get("usage") or {}).get("total_tokens", 0)
            return texto, tokens
        if resp.status_code in (401, 403):
            raise AdapterError(StatusVoz.SEM_AUTH, "auth do proxy")
        if resp.status_code == 429:
            raise AdapterError(StatusVoz.SEM_QUOTA, "rate limit do proxy")
        if 500 <= resp.status_code < 600:
            raise AdapterError(StatusVoz.ERRO_API, f"http {resp.status_code}", transient=True)
        raise AdapterError(StatusVoz.ERRO_API, f"http {resp.status_code}")
