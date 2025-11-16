from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List

import httpx


@dataclass
class Example:
    query: str
    expect_contains: List[str]


def load_examples(path: str) -> List[Example]:
    items: List[Example] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            items.append(Example(query=obj["query"], expect_contains=list(obj.get("expect_contains", []))))
    return items


def main():
    base = "http://localhost:8001/api/ai"
    with httpx.Client(timeout=30.0) as client:
        # ensure index
        r = client.post(f"{base}/index")
        r.raise_for_status()
        print("Indexed:", r.json())

        examples = load_examples("ai/evals/examples.jsonl")
        total = len(examples)
        hits = 0
        for ex in examples:
            r = client.post(f"{base}/answer", json={"query": ex.query, "top_k": 5})
            r.raise_for_status()
            data = r.json()
            ans = (data.get("answer") or "").lower()
            ok = all(s.lower() in ans for s in ex.expect_contains)
            hits += 1 if ok else 0
            print("Q:", ex.query)
            print("A:", (data.get("answer") or "")[:200].replace("\n", " "))
            print("OK:", ok)
            print("---")
        print(f"Score: {hits}/{total} = {hits / total if total else 0:.2f}")


if __name__ == "__main__":
    main()
