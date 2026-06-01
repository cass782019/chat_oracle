"""secrets_config — resolução segura de segredos e configuração do Chat Oracle.

API pública:
    get_secret(nome)            -> EntradaConfig (tri-estado)
    get_param(nome, default)    -> str
    reload()                    -> recarrega a cadeia sob demanda (RF-07)
    init_logging()              -> instala o mascaramento no root logger
    log_presenca(chaves)        -> registra presença/ausência por chave (sem valor)

Precedência: variável de ambiente → ~/.claude/.adversarial.env → config externa.
Nenhum segredo é gravado em log (mascarado) nem em arquivo versionado.
Deriva da RN-08 de _reversa_sdd/domain.md.
"""

from __future__ import annotations

import logging
from typing import Iterable, Optional

from .masking import install_on_root, mask_value, shared_masker
from .models import EntradaConfig, Estado, Origem
from .resolver import Resolver, build_default_resolver

__all__ = [
    "get_secret",
    "get_param",
    "reload",
    "init_logging",
    "log_presenca",
    "EntradaConfig",
    "Estado",
    "Origem",
]

logger = logging.getLogger("secrets_config")

_resolver: Resolver = build_default_resolver()


def init_logging() -> None:
    """Instala o mascaramento de segredos no root logger (idempotente)."""
    install_on_root()


def get_secret(nome: str) -> EntradaConfig:
    """Resolve um segredo pela cadeia de precedência. Nunca lança ao chamador."""
    return _resolver.resolve(nome)


def get_param(nome: str, default: Optional[str] = None) -> str:
    """Resolve um parâmetro não sensível, com fallback para defaults conhecidos."""
    return _resolver.get_param(nome, default)


def reload() -> None:
    """Recarrega a configuração sob demanda, sem reiniciar o processo (RF-07)."""
    _resolver.reload()


def log_presenca(chaves: Iterable[str]) -> None:
    """Loga presença/ausência de cada chave SEM expor o valor (RF-03, observabilidade)."""
    init_logging()
    for chave in chaves:
        entrada = _resolver.resolve(chave)
        if entrada.estado is Estado.PRESENTE:
            detalhe = "presente"
            if entrada.sensivel and entrada.valor is not None:
                detalhe = f"presente ({mask_value(entrada.valor)})"
            logger.info("config %s: %s [origem=%s]", chave, detalhe, entrada.origem.value)
        else:
            logger.info("config %s: %s", chave, entrada.estado.value)
