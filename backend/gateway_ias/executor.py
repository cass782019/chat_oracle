"""Executor comum: timeout, retry com backoff e classificação de status.

Envolve qualquer VoiceAdapter garantindo que:
- a chamada respeita um timeout por voz (RN-07, watchdog);
- erro transitório dispara retry com backoff (RN-09);
- qualquer falha vira ResultadoVoz com StatusVoz, nunca exceção (RN-01).
"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from typing import Iterable, List, Optional

from .base import AdapterError, VoiceAdapter
from .models import ResultadoVoz, StatusVoz, Voz

logger = logging.getLogger("gateway_ias")

DEFAULT_TIMEOUT_S = 180.0
MAX_RETRIES = 2
BACKOFF_BASE_S = 2.0


def _now_ms() -> int:
    return int(time.monotonic() * 1000)


def invoke_one(
    adapter: VoiceAdapter,
    prompt: str,
    params: Optional[dict] = None,
    timeout_s: float = DEFAULT_TIMEOUT_S,
) -> ResultadoVoz:
    """Invoca uma voz com timeout, retry e classificação. Nunca lança."""
    inicio = _now_ms()
    tentativa = 0
    while True:
        try:
            with ThreadPoolExecutor(max_workers=1) as ex:
                fut = ex.submit(adapter.call, prompt, params)
                texto, tokens = fut.result(timeout=timeout_s)
            return ResultadoVoz(
                voz=adapter.voz,
                status=StatusVoz.EXECUTOU,
                texto=texto or "",
                latencia_ms=_now_ms() - inicio,
                tokens=tokens or 0,
            )
        except FuturesTimeout:
            return ResultadoVoz(
                voz=adapter.voz,
                status=StatusVoz.TIMEOUT,
                latencia_ms=_now_ms() - inicio,
            )
        except AdapterError as exc:
            if exc.transient and tentativa < MAX_RETRIES:
                espera = BACKOFF_BASE_S * (2 ** tentativa)
                logger.warning(
                    "voz %s erro transitorio (%s), retry %d em %.1fs",
                    adapter.voz.value, exc.status.value, tentativa + 1, espera,
                )
                time.sleep(espera)
                tentativa += 1
                continue
            return ResultadoVoz(
                voz=adapter.voz,
                status=exc.status,
                latencia_ms=_now_ms() - inicio,
            )
        except Exception as exc:  # qualquer outra falha não derruba o chamador
            logger.warning("voz %s erro inesperado: %s", adapter.voz.value, exc)
            return ResultadoVoz(
                voz=adapter.voz,
                status=StatusVoz.ERRO_API,
                latencia_ms=_now_ms() - inicio,
            )


def invoke_many_adapters(
    adapters: Iterable[VoiceAdapter],
    prompt: str,
    params: Optional[dict] = None,
    timeout_s: float = DEFAULT_TIMEOUT_S,
) -> List[ResultadoVoz]:
    """Invoca várias vozes em paralelo, isolando falhas (D-09)."""
    adapters = list(adapters)
    if not adapters:
        return []
    with ThreadPoolExecutor(max_workers=len(adapters)) as pool:
        futs = [
            pool.submit(invoke_one, a, prompt, params, timeout_s) for a in adapters
        ]
        return [f.result() for f in futs]
