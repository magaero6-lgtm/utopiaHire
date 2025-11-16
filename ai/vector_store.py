from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional


try:
    import numpy as np  # type: ignore
except Exception:  # pragma: no cover
    np = None  # type: ignore


def _get_numpy() -> Optional[Any]:
    """Safely fetch numpy module, detecting stale module state after reloads."""
    global np
    # Re-import to detect changes in sys.modules after reloads
    if "numpy" not in sys.modules:
        try:
            import numpy
            np = numpy
        except Exception:
            pass
    return np


@dataclass
class VectorItem:
    id: str
    text: str
    meta: Dict[str, Any]


class SimpleVectorStore:
    def __init__(self, dir_path: Path):
        self.dir = dir_path
        self.vectors_path = self.dir / "vectors.npz"
        self.meta_path = self.dir / "meta.jsonl"
        self.dim: int | None = None

        self._matrix = None
        self._meta: List[VectorItem] = []

    def _ensure_numpy(self):
        """Raise a clear error if numpy is missing, suggesting a server restart."""
        np_check = _get_numpy()
        if np_check is None:
            raise RuntimeError(
                "numpy is required for vector store but is not available. "
                "This typically means numpy was not installed in your environment. "
                "Ensure numpy is installed via `pip install numpy` and restart the server."
            )

    def load(self) -> int:
        self._ensure_numpy()
        np_check = _get_numpy()
        if self.vectors_path.exists():
            with np_check.load(self.vectors_path) as data:  # type: ignore[attr-defined]
                self._matrix = data["M"]
                self.dim = self._matrix.shape[1]
        if self.meta_path.exists():
            self._meta = []
            with self.meta_path.open("r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    obj = json.loads(line)
                    self._meta.append(VectorItem(id=obj["id"], text=obj["text"], meta=obj.get("meta", {})))
        return len(self._meta)

    def save(self):
        self._ensure_numpy()
        np_check = _get_numpy()
        self.dir.mkdir(parents=True, exist_ok=True)
        if self._matrix is not None:
            np_check.savez_compressed(self.vectors_path, M=self._matrix)  # type: ignore[attr-defined]
        with self.meta_path.open("w", encoding="utf-8") as f:
            for it in self._meta:
                f.write(json.dumps({"id": it.id, "text": it.text, "meta": it.meta}, ensure_ascii=False) + "\n")

    def build(self, vectors: List[List[float]], items: List[VectorItem]):
        self._ensure_numpy()
        np_check = _get_numpy()
        if not vectors:
            self._matrix = None
            self._meta = []
            self.dim = None
            self.save()
            return
        M = np_check.array(vectors, dtype=np_check.float32)
        self._matrix = M
        self.dim = M.shape[1]
        self._meta = items
        self.save()

    def search(self, query_vec: List[float], top_k: int = 5) -> List[Tuple[VectorItem, float]]:
        self._ensure_numpy()
        np_check = _get_numpy()
        if self._matrix is None or not self._meta:
            return []
        q = np_check.array(query_vec, dtype=np_check.float32)
        M = self._matrix
        sims = M @ q / (np_check.linalg.norm(M, axis=1) * (np_check.linalg.norm(q) + 1e-9) + 1e-9)
        order = np_check.argsort(-sims)
        results: List[Tuple[VectorItem, float]] = []
        for idx in order[:top_k]:
            results.append((self._meta[int(idx)], float(sims[int(idx)])))
        return results
