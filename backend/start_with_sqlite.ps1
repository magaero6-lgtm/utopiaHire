# Clear DATABASE_URL to use SQLite from .env.development
$env:DATABASE_URL = ""
Write-Host "Cleared DATABASE_URL environment variable" -ForegroundColor Green
Write-Host "Starting backend with SQLite..." -ForegroundColor Cyan
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
