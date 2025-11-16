from __future__ import annotations

from pathlib import Path
from typing import Dict, Any, List

from ..clients import OllamaClient
from ..settings import AISettings
from .retrieval import search_index


def answer_query(index_dir: Path, query: str, top_k: int = 5, settings: AISettings | None = None) -> Dict[str, Any]:
    settings = settings or AISettings.load("ai/.env.ai")
    client = OllamaClient(settings)

    hits = search_index(index_dir, query, top_k=top_k, settings=settings)
    if not hits:
        return {"answer": "I don’t have enough indexed information to answer that yet.", "citations": [], "used_model": settings.model}

    context_blocks: List[str] = []
    citations: List[Dict[str, Any]] = []
    for item, score in hits:
        ref = f"[{item.id}]"
        context_blocks.append(f"{ref} {item.text}")
        citations.append({"id": item.id, "score": score, "snippet": item.text, "meta": item.meta})

    system = (
        "You are a concise assistant. Use ONLY the provided context. Cite sources like [id]."
        " If the context is insufficient, say so explicitly and ask for more info."
    )
    user = (
        "Context:\n" + "\n".join(context_blocks) + "\n\n" + f"Question: {query}\n"
        "Answer succinctly in 6-10 sentences with citations."
    )
    res = client.chat([
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ], model=settings.model, temperature=settings.temperature, max_tokens=settings.max_tokens)

    content = _extract_content_from_ollama_response(res)
    if not content or not content.strip():
        content = f"(Unable to extract answer text. Please try your query again.)"
    
    return {"answer": content, "citations": citations, "used_model": settings.model}


def _extract_content_from_ollama_response(res: Any) -> str:
    """Extract answer text from various Ollama response formats."""
    if not isinstance(res, dict):
        return ""
    
    # Standard Ollama: { "message": { "content": "..." } }
    if "message" in res and isinstance(res["message"], dict):
        content = res["message"].get("content", "")
        if isinstance(content, str) and content.strip():
            return content
    
    # Alternative: { "response": "..." }
    if "response" in res and isinstance(res["response"], str):
        if res["response"].strip():
            return res["response"]
    
    # Direct content field: { "content": "..." }
    if "content" in res and isinstance(res["content"], str):
        if res["content"].strip():
            return res["content"]
    
    # Last resort: check for 'text' field
    if "text" in res and isinstance(res["text"], str):
        if res["text"].strip():
            return res["text"]
    
    return ""
