"""Smoke do gateway_ias (T014): invoca cada voz e imprime status/latência.

NÃO expõe credenciais. Claude exige o proxyclaude vivo em localhost:8000; as
demais são best-effort (status sem_auth/erro_api é resultado válido do smoke,
desde que NÃO haja exceção).

Uso:  python backend/tests/smoke_gateway.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gateway_ias  # noqa: E402


def main() -> int:
    prompt = "Diga ola em uma palavra."
    for voz in ("claude", "deepseek", "gemini", "codex"):
        r = gateway_ias.invoke(voz, prompt, timeout_s=30)
        amostra = (r.texto[:40] + "…") if len(r.texto) > 40 else r.texto
        print(f"{voz:9s} -> status={r.status.value:9s} latencia={r.latencia_ms}ms texto={amostra!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
