"""Engine do debate — máquina de estados por rodada.

proposta → crítica (N rodadas) → juiz → parada (consenso ou rodadas_max) →
síntese. Consome gateway_ias.invoke_many; degradação graciosa (voz que falha
vira ausência, debate nunca trava — RN-01); emite eventos ao sink; monta a
participação e o ResultadoDebate.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Optional

# gateway_ias é pacote irmão em backend/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gateway_ias  # noqa: E402

from .eventsink import EventSink, InMemorySink  # noqa: E402
from .juiz import parse_juiz  # noqa: E402
from .models import (  # noqa: E402
    Evento,
    Papel,
    ParticipacaoVoz,
    ResultadoDebate,
    TipoEvento,
    Veredito,
)
from .papeis import prompt_para  # noqa: E402


def _voz_str(v) -> str:
    return v.value if hasattr(v, "value") else str(v)


class _Tracker:
    """Acompanha a participação por voz ao longo do debate."""

    def __init__(self, vozes: List[str]):
        self.part: Dict[str, ParticipacaoVoz] = {
            v: ParticipacaoVoz(voz=v, presente=True, ultimo_status="pendente")
            for v in vozes
        }

    def garantir(self, voz: str) -> None:
        if voz not in self.part:
            self.part[voz] = ParticipacaoVoz(voz=voz, presente=True, ultimo_status="pendente")

    def marcar(self, voz: str, status: str) -> bool:
        """Atualiza o status; devolve True se a voz executou."""
        self.garantir(voz)
        p = self.part[voz]
        p.ultimo_status = status
        if status == "executou":
            return True
        p.presente = False
        p.motivo = status
        return False

    def lista(self) -> List[ParticipacaoVoz]:
        return list(self.part.values())


def executar_debate(
    pergunta: str,
    vozes: List[str],
    papeis: Optional[Dict[str, str]] = None,
    rodadas_max: int = 2,
    sink: Optional[EventSink] = None,
) -> ResultadoDebate:
    papeis = papeis or {}
    sink = sink if sink is not None else InMemorySink()
    vozes = [_voz_str(v) for v in vozes]
    juiz_voz = papeis.get("juiz", vozes[0] if vozes else None)
    sint_voz = papeis.get("sintetizador", vozes[0] if vozes else None)

    tracker = _Tracker(vozes)
    eventos: List[Evento] = []

    def emitir(rodada, tipo, conteudo, voz=None, status=None):
        ev = Evento(rodada=rodada, tipo=tipo, conteudo=conteudo, voz=voz, status_voz=status)
        eventos.append(ev)
        sink.on_event(ev)

    ativos = list(vozes)

    # --- Rodada 1: proposta ---
    if ativos:
        prompt = prompt_para(Papel.PROPONENTE, pergunta, [])
        for r in gateway_ias.invoke_many(ativos, prompt):
            voz = _voz_str(r.voz)
            ok = tracker.marcar(voz, r.status.value)
            if ok:
                emitir(1, TipoEvento.PROPOSTA, r.texto, voz, r.status.value)
            else:
                emitir(1, TipoEvento.AUSENCIA, "", voz, r.status.value)
        ativos = [v for v in ativos if tracker.part[v].presente]

    # --- Rodadas de crítica + juiz ---
    consenso = False
    conflitos: list = []
    rodadas_executadas = 1 if vozes else 0
    rodada = 2
    while rodada <= rodadas_max and ativos:
        prompt_c = prompt_para(Papel.CRITICO, pergunta, eventos)
        for r in gateway_ias.invoke_many(ativos, prompt_c):
            voz = _voz_str(r.voz)
            ok = tracker.marcar(voz, r.status.value)
            if ok:
                emitir(rodada, TipoEvento.CRITICA, r.texto, voz, r.status.value)
            else:
                emitir(rodada, TipoEvento.AUSENCIA, "", voz, r.status.value)
        ativos = [v for v in ativos if tracker.part[v].presente]
        rodadas_executadas = rodada

        # Juiz declara consenso
        if juiz_voz:
            rj = gateway_ias.invoke(juiz_voz, prompt_para(Papel.JUIZ, pergunta, eventos))
            tracker.marcar(_voz_str(rj.voz), rj.status.value)
            if rj.status.value == "executou":
                emitir(rodada, TipoEvento.JUIZ, rj.texto, juiz_voz, rj.status.value)
                consenso, conflitos = parse_juiz(rj.texto)
                if consenso:
                    break
        rodada += 1

    # --- Síntese ---
    veredito_texto = ""
    houve_resposta = any(
        e.tipo in (TipoEvento.PROPOSTA, TipoEvento.CRITICA) for e in eventos
    )
    if not houve_resposta:
        veredito_texto = "Nenhuma voz participou do debate."
    elif sint_voz:
        rs = gateway_ias.invoke(sint_voz, prompt_para(Papel.SINTETIZADOR, pergunta, eventos))
        tracker.marcar(_voz_str(rs.voz), rs.status.value)
        if rs.status.value == "executou":
            veredito_texto = rs.texto
        else:
            veredito_texto = "Veredito não sintetizado (sintetizador indisponível)."
    if not consenso and houve_resposta and not veredito_texto.startswith("Veredito não"):
        # Anota divergência persistente quando não houve consenso até o fim.
        pass

    veredito = Veredito(texto=veredito_texto, consenso=consenso, conflitos=conflitos)
    emitir(rodadas_executadas, TipoEvento.VEREDITO, veredito_texto, None, None)

    return ResultadoDebate(
        pergunta=pergunta,
        veredito=veredito,
        participacao=tracker.lista(),
        rodadas_executadas=rodadas_executadas,
        eventos=eventos,
    )
