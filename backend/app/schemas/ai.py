from __future__ import annotations

from typing import List, Optional, Any
from pydantic import BaseModel, Field


class AIIndexResponse(BaseModel):
    count: int = Field(..., description="Number of documents indexed")


class AICitation(BaseModel):
    id: str
    score: float
    snippet: str
    meta: dict[str, Any] = {}


class AIAnswerRequest(BaseModel):
    query: str
    top_k: int = 5


class AIAnswerResponse(BaseModel):
    answer: str
    citations: List[AICitation] = []
    used_model: Optional[str] = None


class AIHealthResponse(BaseModel):
    available: bool = Field(..., description="Whether the AI backend is reachable and responsive")
    url: Optional[str] = Field(None, description="The configured Ollama base URL")
    version: Optional[str] = Field(None, description="Ollama server version, if available")
    model: Optional[str] = Field(None, description="Configured interview generation model")
    has_model: Optional[bool] = Field(None, description="Whether the configured model is present on the server")
    ai_enabled: Optional[bool] = Field(None, description="Whether interview AI is enabled in settings")
    ai_required: Optional[bool] = Field(None, description="Whether AI is required (no fallback)")
    error: Optional[str] = Field(None, description="Error details if unavailable")
