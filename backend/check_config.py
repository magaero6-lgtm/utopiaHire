"""Quick script to check configuration loading."""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.config import get_settings

settings = get_settings()

print("=" * 60)
print("Configuration Check")
print("=" * 60)
print(f"Environment: {settings.environment}")
print(f"Database URL: {settings.database_url}")
print(f"Debug: {settings.debug}")
print(f"Ollama URL: {settings.ollama_url}")
print(f"Interview AI Enabled: {settings.interview_ai_enabled}")
print(f"Interview AI Required: {settings.interview_ai_required}")
print(f"Interview Generation Model: {settings.interview_generation_model}")
print("=" * 60)

# Check if DATABASE_URL is pointing to PostgreSQL when it shouldn't
if "postgresql" in settings.database_url and settings.environment == "development":
    print("\n⚠️  WARNING: Using PostgreSQL in development mode!")
    print("   Check if SUPABASE_URL or DATABASE_URL environment variable is set.")
    print("   For local development, use SQLite by unsetting those vars.\n")
elif "sqlite" in settings.database_url:
    print("\n✓ Using SQLite (good for local development)")
    db_file = settings.database_url.split("///")[-1]
    db_path = Path(db_file)
    if db_path.exists():
        print(f"  Database file exists: {db_path.absolute()}")
    else:
        print(f"  Database file will be created: {db_path.absolute()}")
