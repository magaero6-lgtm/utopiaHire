from __future__ import annotations

from typing import Any, Dict, List
from .settings import AISettings


class OllamaUnavailable(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, settings: AISettings):
        self.settings = settings
        try:
            import ollama  # type: ignore
        except Exception as e:  # pragma: no cover
            raise OllamaUnavailable(
                "ollama package is not installed. Activate ai/.venv and `pip install ollama`."
            ) from e
        self._ollama = ollama
        # Configure host via environment variable consumed by the client
        import os

        os.environ.setdefault("OLLAMA_HOST", settings.ollama_host)

    def chat(self, messages: List[Dict[str, str]], model: str | None = None, temperature: float | None = None, max_tokens: int | None = None) -> Dict[str, Any]:
        mdl = model or self.settings.model
        temp = self.settings.temperature if temperature is None else temperature
        max_t = self.settings.max_tokens if max_tokens is None else max_tokens
        return self._ollama.chat(model=mdl, messages=messages, options={"temperature": temp, "num_predict": max_t})

    def embed(self, text: str, model: str | None = None) -> List[float]:
        mdl = model or self.settings.embedding_model
        res = self._ollama.embeddings(model=mdl, prompt=text)
        return list(res["embedding"])  # type: ignore[index]
