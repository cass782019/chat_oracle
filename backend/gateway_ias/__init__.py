"""gateway_ias — interface única das vozes de IA do Chat Oracle.

API pública:
    invoke(voz, prompt, params=None, timeout_s=180)         -> ResultadoVoz
    invoke_many(vozes, prompt, params=None, timeout_s=180)  -> list[ResultadoVoz]

Vozes suportadas: claude (proxyclaude), deepseek (API), gemini (CLI), codex (CLI).
Qualquer falha de voz vira status no ResultadoVoz, nunca exceção (RN-01).
Consome o secrets_config (feature 001) para credenciais.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Union

from .base import VoiceAdapter
from .claude_adapter import ClaudeAdapter
from .codex_adapter import CodexAdapter
from .deepseek_adapter import DeepSeekAdapter
from .executor import DEFAULT_TIMEOUT_S, invoke_many_adapters, invoke_one
from .gemini_adapter import GeminiAdapter
from .models import ResultadoVoz, StatusVoz, Voz

__all__ = [
    "invoke",
    "invoke_many",
    "ResultadoVoz",
    "StatusVoz",
    "Voz",
    "register_adapter",
]

# Registry voz -> instância de adapter. Construído uma vez.
_REGISTRY: Dict[Voz, VoiceAdapter] = {
    Voz.CLAUDE: ClaudeAdapter(),
    Voz.DEEPSEEK: DeepSeekAdapter(),
    Voz.GEMINI: GeminiAdapter(),
    Voz.CODEX: CodexAdapter(),
}


def register_adapter(voz: Voz, adapter: VoiceAdapter) -> None:
    """Substitui o adapter de uma voz (útil para testes/mocks)."""
    _REGISTRY[voz] = adapter


def _coerce(voz: Union[Voz, str]) -> Voz:
    return voz if isinstance(voz, Voz) else Voz(voz)


def invoke(
    voz: Union[Voz, str],
    prompt: str,
    params: Optional[dict] = None,
    timeout_s: float = DEFAULT_TIMEOUT_S,
) -> ResultadoVoz:
    """Invoca uma voz pela interface única. Nunca lança ao chamador."""
    v = _coerce(voz)
    adapter = _REGISTRY.get(v)
    if adapter is None:
        return ResultadoVoz(voz=v, status=StatusVoz.ERRO_API, texto="voz desconhecida")
    return invoke_one(adapter, prompt, params, timeout_s)


def invoke_many(
    vozes: Iterable[Union[Voz, str]],
    prompt: str,
    params: Optional[dict] = None,
    timeout_s: float = DEFAULT_TIMEOUT_S,
) -> List[ResultadoVoz]:
    """Invoca várias vozes em paralelo, isolando falhas (D-09)."""
    adapters = [_REGISTRY[_coerce(v)] for v in vozes if _coerce(v) in _REGISTRY]
    return invoke_many_adapters(adapters, prompt, params, timeout_s)
