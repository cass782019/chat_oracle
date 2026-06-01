"""Prompts por papel (decisão D-05).

Cada papel molda o prompt enviado ao gateway. prompt_para monta o texto a partir
da pergunta original e do histórico das rodadas anteriores.
"""

from __future__ import annotations

from typing import List

from .models import Evento, Papel, TipoEvento

_INSTRUCOES = {
    Papel.PROPONENTE: (
        "Você é um PROPONENTE. Responda à pergunta abaixo com a sua melhor "
        "solução, de forma objetiva e tecnicamente justificada."
    ),
    Papel.CRITICO: (
        "Você é um CRÍTICO ADVERSARIAL. Analise as respostas das outras vozes e "
        "aponte falhas, riscos, lacunas e premissas frágeis. Seja específico."
    ),
    Papel.REVISOR_FACTUAL: (
        "Você é um REVISOR FACTUAL. Verifique as afirmações feitas e sinalize o "
        "que parece incorreto, desatualizado ou sem evidência."
    ),
    Papel.JUIZ: (
        "Você é o JUIZ. Avalie as respostas e críticas e decida se há CONSENSO. "
        "Responda SOMENTE com um JSON no formato: "
        '{"consenso": true|false, "resumo_consenso": "...", '
        '"conflitos": [{"tema": "...", "posicoes": ["..."]}]}'
    ),
    Papel.SINTETIZADOR: (
        "Você é o SINTETIZADOR. Consolide um veredito final em prosa, citando os "
        "pontos de concordância e os de conflito que permaneceram."
    ),
}


def _render_historico(historico: List[Evento]) -> str:
    if not historico:
        return ""
    linhas = []
    for ev in historico:
        quem = ev.voz or "orquestrador"
        linhas.append(f"[rodada {ev.rodada}] {quem} ({ev.tipo.value}): {ev.conteudo}")
    return "\n".join(linhas)


def prompt_para(papel: Papel, pergunta: str, historico: List[Evento]) -> str:
    """Monta o prompt de um papel com a pergunta e o histórico."""
    partes = [_INSTRUCOES[papel], "", f"PERGUNTA: {pergunta}"]
    hist = _render_historico(historico)
    if hist:
        partes += ["", "HISTÓRICO DO DEBATE:", hist]
    return "\n".join(partes)
