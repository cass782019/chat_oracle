"""Adaptador da voz DeepSeek via API REST.

Chave resolvida pelo secrets_config (feature 001). Sem chave, retorna sem_auth
sem chamar a rede (RN-01 degradação graciosa). Contrato em
_reversa_forward/002-gateway-ias/interfaces/deepseek-rest.md.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional, Tuple

from .base import AdapterError, VoiceAdapter
from .models import StatusVoz, Voz

# secrets_config vive em backend/ (mesmo nível deste pacote).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import secrets_config  # noqa: E402


class DeepSeekAdapter(VoiceAdapter):
    voz = Voz.DEEPSEEK

    def call(self, prompt: str, params: Optional[dict] = None) -> Tuple[str, int]:
        import requests  # import tardio

        params = params or {}
        chave = secrets_config.get_secret("DEEPSEEK_API_KEY")
        if not chave.presente or not chave.valor:
            raise AdapterError(StatusVoz.SEM_AUTH, "DEEPSEEK_API_KEY ausente")

        base = secrets_config.get_param("DEEPSEEK_API_BASE").rstrip("/")
        modelo = params.get("model", secrets_config.get_param("DEEPSEEK_MODEL"))
        payload = {
            "model": modelo,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        headers = {"Authorization": f"Bearer {chave.valor}"}
        try:
            resp = requests.post(
                f"{base}/chat/completions",
                json=payload,
                headers=headers,
                timeout=params.get("http_timeout", 170),
            )
        except requests.exceptions.RequestException as exc:
            raise AdapterError(StatusVoz.ERRO_API, str(exc), transient=True)

        if resp.status_code == 200:
            data = resp.json()
            texto = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            tokens = (data.get("usage") or {}).get("total_tokens", 0)
            return texto, tokens
        if resp.status_code in (401, 403):
            raise AdapterError(StatusVoz.SEM_AUTH, "auth do DeepSeek")
        if resp.status_code == 429:
            raise AdapterError(StatusVoz.SEM_QUOTA, "quota do DeepSeek")
        if 500 <= resp.status_code < 600:
            raise AdapterError(StatusVoz.ERRO_API, f"http {resp.status_code}", transient=True)
        raise AdapterError(StatusVoz.ERRO_API, f"http {resp.status_code}")
