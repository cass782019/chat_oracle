"""FastAPI app do Chat Oracle (feature 005).

Endpoints:
    GET /debate/stream  -> SSE (text/event-stream) com o debate ao vivo
    GET /debate/{id}    -> debate persistido
    GET /conversas      -> histórico
    GET /health

CORS restrito à origem do dev server do Vite (localhost:5173).
EventSource do browser é GET-only, por isso o stream é um GET com query params.
"""

from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .debate_service import carregar, listar, stream_debate
from .models_api import DebateRequest

app = FastAPI(title="Chat Oracle API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/debate/stream")
def debate_stream(
    pergunta: str = Query(..., min_length=1),
    vozes: str = Query("claude,deepseek,gemini,codex"),
    juiz: Optional[str] = Query(None),
    sintetizador: Optional[str] = Query(None),
    rodadas_max: int = Query(2, ge=1, le=10),
    conversa_id: Optional[int] = Query(None),
    titulo: Optional[str] = Query(None),
):
    lista_vozes = [v.strip() for v in vozes.split(",") if v.strip()]
    papeis = {}
    if juiz:
        papeis["juiz"] = juiz
    if sintetizador:
        papeis["sintetizador"] = sintetizador
    req = DebateRequest(
        pergunta=pergunta,
        vozes=lista_vozes,
        papeis=papeis,
        rodadas_max=rodadas_max,
        conversa_id=conversa_id,
        titulo=titulo,
    )
    return StreamingResponse(stream_debate(req), media_type="text/event-stream")


@app.get("/debate/{debate_id}")
def get_debate(debate_id: int):
    d = carregar(debate_id)
    if d is None:
        raise HTTPException(status_code=404, detail="debate não encontrado")
    return d


@app.get("/conversas")
def get_conversas(tag: Optional[str] = None, desde: Optional[str] = None):
    return listar(tag=tag, desde=desde)
