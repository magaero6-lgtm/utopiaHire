from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv  # type: ignore
except Exception:  # pragma: no cover
    load_dotenv = None  # type: ignore


@dataclass
class AISettings:
    ollama_host: str = "http://localhost:11434"
    model: str = "llama3.1:8b-instruct"
    embedding_model: str = "nomic-embed-text"
    temperature: float = 0.2
    max_tokens: int = 2048

    @classmethod
    def load(cls, env_path: str | None = None) -> "AISettings":
        # Allow override via AI_ENV_FILE
        env_path = os.getenv("AI_ENV_FILE", env_path or "ai/.env.ai")
        if load_dotenv:
            try:
                # If a relative path is provided, try a few common roots
                candidate_paths = []
                p = Path(str(env_path))
                if p.is_absolute():
                    candidate_paths.append(p)
                else:
                    candidate_paths.append(Path.cwd() / p)
                    candidate_paths.append(Path.cwd().parent / p)
                    candidate_paths.append(Path.cwd().parent.parent / p)
                    # also try relative to this file (repo root assumption)
                    here = Path(__file__).resolve()
                    candidate_paths.append(here.parent.parent / p)  # ai/../ai/.env.ai -> repo/ai/.env.ai
                    candidate_paths.append(here.parents[3] / p if len(here.parents) > 3 else here.parent / p)

                loaded = False
                for cp in candidate_paths:
                    if cp.exists():
                        load_dotenv(cp.as_posix(), override=True)
                        loaded = True
                        break
                if not loaded:
                    # Fallback: try the given path directly
                    load_dotenv(str(env_path), override=True)
            except Exception:
                # Best-effort: ignore load errors and rely on process env/defaults
                pass
        return cls(
            ollama_host=os.getenv("OLLAMA_HOST", cls.ollama_host),
            model=os.getenv("AI_MODEL", cls.model),
            embedding_model=os.getenv("EMBEDDING_MODEL", cls.embedding_model),
            temperature=float(os.getenv("AI_TEMPERATURE", str(cls.temperature))),
            max_tokens=int(os.getenv("AI_MAX_TOKENS", str(cls.max_tokens))),
        )
