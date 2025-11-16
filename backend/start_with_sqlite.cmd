@echo off
REM Clear DATABASE_URL to use SQLite from .env.development
set DATABASE_URL=
echo Cleared DATABASE_URL environment variable
echo Starting backend with SQLite...
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
