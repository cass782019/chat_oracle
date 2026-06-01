"""Resolução de segredos e parâmetros pela cadeia de provedores.

Núcleo do componente: percorre a cadeia em ordem de precedência, devolve um
EntradaConfig tri-estado (presente/ausente/erro_fonte), marca o que é sensível e
registra os segredos resolvidos no masker para garantir o mascaramento em log.
"""

from __future__ import annotations

import logging
from typing import Callable, List, Optional

from .masking import shared_masker
from .models import EntradaConfig, Estado, Origem
from .providers import (
    EnvProvider,
    ExternalConfigProvider,
    FileProvider,
    Provider,
)

logger = logging.getLogger("secrets_config")

# Defaults de parâmetros não sensíveis (T009), derivados do RN-08 do domain.md.
DEFAULT_PARAMS = {
    "DEEPSEEK_MODEL": "deepseek-chat",
    "DEEPSEEK_API_BASE": "https://api.deepseek.com/v1",
}

_SENSITIVE_MARKERS = ("KEY", "TOKEN", "SECRET", "PASSWORD", "APIKEY")


def _default_sensivel(chave: str) -> bool:
    upper = chave.upper()
    return any(marker in upper for marker in _SENSITIVE_MARKERS)


class Resolver:
    """Resolve segredos e parâmetros por uma cadeia de provedores."""

    def __init__(
        self,
        providers: List[Provider],
        sensivel: Optional[Callable[[str], bool]] = None,
    ) -> None:
        self._providers = providers
        self._sensivel = sensivel or _default_sensivel

    def resolve(self, chave: str) -> EntradaConfig:
        sensivel = self._sensivel(chave)
        teve_erro = False
        for provider in self._providers:
            try:
                valor = provider.get(chave)
            except Exception as exc:  # erro de IO/fonte: ignora e segue (EC)
                teve_erro = True
                logger.warning(
                    "falha ao ler chave %s da origem %s: %s",
                    chave,
                    provider.origem.value,
                    exc,
                )
                continue
            if valor is not None and valor != "":
                if sensivel:
                    shared_masker().register(valor)
                return EntradaConfig(
                    chave=chave,
                    valor=valor,
                    origem=provider.origem,
                    sensivel=sensivel,
                    estado=Estado.PRESENTE,
                )
        estado = Estado.ERRO_FONTE if teve_erro else Estado.AUSENTE
        return EntradaConfig(
            chave=chave,
            valor=None,
            origem=Origem.NENHUMA,
            sensivel=sensivel,
            estado=estado,
        )

    def get_param(self, chave: str, default: Optional[str] = None) -> str:
        """Parâmetro não sensível: cai para DEFAULT_PARAMS, depois para default."""
        entrada = self.resolve(chave)
        if entrada.presente and entrada.valor is not None:
            return entrada.valor
        if chave in DEFAULT_PARAMS:
            return DEFAULT_PARAMS[chave]
        return default if default is not None else ""

    def reload(self) -> None:
        for provider in self._providers:
            reload_fn = getattr(provider, "reload", None)
            if callable(reload_fn):
                reload_fn()


def build_default_resolver() -> Resolver:
    """Cadeia padrão: ambiente → ~/.claude/.adversarial.env → config externa."""
    return Resolver(
        providers=[
            EnvProvider(),
            FileProvider(),
            ExternalConfigProvider(),
        ]
    )
