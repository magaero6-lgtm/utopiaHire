from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


def info(msg: str) -> None:
    print(f"[backend] {msg}")


def read_database_url_from_env_file(env_path: Path) -> str | None:
    try:
        if not env_path.exists():
            return None
        for line in env_path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\s*DATABASE_URL\s*=\s*(.+)\s*$", line)
            if m:
                return m.group(1).strip()
    except Exception:
        return None
    return None


def ensure_backend_venv(backend_dir: Path, install_deps: bool) -> Path:
    venv_dir = backend_dir / ".venv"
    venv_python = venv_dir / "Scripts" / "python.exe"
    created = False
    if not venv_python.exists():
        info("Creating backend virtual environment (.venv)...")
        subprocess.check_call([sys.executable, "-m", "venv", str(venv_dir)])
        created = True
        # upgrade pip
        subprocess.check_call([str(venv_python), "-m", "pip", "install", "-U", "pip"])
    if install_deps or created:
        info("Installing backend dependencies...")
        subprocess.check_call([str(venv_python), "-m", "pip", "install", "-r", str(backend_dir / "requirements.txt")])
        # Ensure email-validator is available for Pydantic EmailStr
        subprocess.check_call([str(venv_python), "-m", "pip", "install", "pydantic[email]"])
    return venv_python


def main() -> int:
    parser = argparse.ArgumentParser(description="Start the UtopiaHire backend reliably on Windows.")
    # Support both GNU style and prior PowerShell flag casing
    parser.add_argument("--database-url", "-DatabaseUrl", dest="database_url", help="SQLAlchemy database URL; defaults to SQLite.")
    parser.add_argument("--install-deps", "-InstallDeps", action="store_true", help="Install/upgrade backend dependencies before starting.")
    parser.add_argument("--background", "-Background", action="store_true", help="Start in background (detached process).")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    backend_dir = root / "backend"
    ai_env = root / "ai" / ".env.ai"

    venv_python = ensure_backend_venv(backend_dir, args.install_deps)

    # Determine database URL: CLI > .env > default SQLite
    db_url = args.database_url or read_database_url_from_env_file(backend_dir / ".env")
    if not db_url:
        db_url = "sqlite+aiosqlite:///./backend/utopiahire.db"
        info(f"DATABASE_URL not provided; defaulting to {db_url}")

    # If URL looks like postgres but psycopg2 is missing, warn and fallback to SQLite unless explicitly set via CLI
    if not args.database_url and db_url.startswith("postgres"):
        try:
            subprocess.check_call([str(venv_python), "-c", "import psycopg2"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            info("psycopg2 not installed; using SQLite for development. Pass --database-url to override.")
            db_url = "sqlite+aiosqlite:///./backend/utopiahire.db"

    env = os.environ.copy()
    env["DATABASE_URL"] = db_url
    # Point to AI env file if present
    if ai_env.exists():
        env["AI_ENV_FILE"] = "ai/.env.ai"

    info("Starting FastAPI (Uvicorn) on http://localhost:8001 ...")
    backend_entry = str(backend_dir / "start_backend.py")
    if args.background:
        # Detach on Windows
        creationflags = subprocess.CREATE_NEW_CONSOLE if sys.platform.startswith("win") else 0
        subprocess.Popen([str(venv_python), backend_entry], env=env, cwd=str(root), creationflags=creationflags)
        info("Backend started in background. Close the spawned window or stop the process to end it.")
        return 0
    else:
        return subprocess.call([str(venv_python), backend_entry], env=env, cwd=str(root))


if __name__ == "__main__":
    raise SystemExit(main())
