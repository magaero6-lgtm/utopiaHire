# AI Workspace (Local + Ollama)

This folder contains optional local-first AI tooling used by the backend.

Quickstart (Windows PowerShell)

```powershell
# Create venv and install deps
python -m venv ai\.venv
ai\.venv\Scripts\Activate.ps1
pip install -U pip
pip install -r ai\requirements.txt

# Create env file
Copy-Item ai\.env.ai.example ai\.env.ai -Force

# Pull models (once)
ollama pull llama3.1:8b-instruct
ollama pull nomic-embed-text

# Smoke test
python - << 'PY'
import os, json
from dotenv import load_dotenv
load_dotenv('ai/.env.ai')
import ollama
res = ollama.chat(model=os.getenv('AI_MODEL','llama3.1:8b-instruct'), messages=[{"role":"user","content":"Hello from AI workspace."}])
print(json.dumps(res, indent=2)[:800])
PY
```

Index sample data and ask question via backend

```powershell
# Start backend in another terminal
$env:DATABASE_URL = 'sqlite+aiosqlite:///./backend/utopiahire.db'
python backend\start_backend.py

# Build index (sample corpus)
Invoke-RestMethod -Uri 'http://localhost:8001/api/ai/index' -Method POST | ConvertTo-Json -Depth 5

# Ask a question
Invoke-RestMethod -Uri 'http://localhost:8001/api/ai/answer' -Method POST -Body (@{ query='React UI engineer skills?' } | ConvertTo-Json) -ContentType 'application/json' | ConvertTo-Json -Depth 5
```

Notes

- This is a minimal RAG scaffolding using Ollama + numpy. Upgrade to Annoy or a vector DB when the corpus grows.
- Keep temperature low for predictability.
- Only index data a user is authorized to access when wiring to real DB.
