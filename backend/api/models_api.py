"""Modelos de transporte da API (Pydantic)."""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel


class DebateRequest(BaseModel):
    pergunta: str
    vozes: List[str] = ["claude", "deepseek", "gemini", "codex"]
    papeis: Dict[str, str] = {}
    rodadas_max: int = 2
    conversa_id: Optional[int] = None
    titulo: Optional[str] = None


class ConversaOut(BaseModel):
    id: int
    titulo: str
    tags: Optional[str] = None
    criado_em: str
