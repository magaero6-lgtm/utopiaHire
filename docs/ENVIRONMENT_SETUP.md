# Environment Setup Guide

## Overview

UtopiaHire uses environment-specific configuration files to separate development and production settings. This approach enhances security and simplifies deployment.

## Environment Files

### Development (`.env.development`)

- **Purpose**: Local development with SQLite
- **Location**: `backend/.env.development`
- **Database**: SQLite (`utopiahire_dev.db`)
- **Committed**: ✅ Yes (safe defaults)
- **Usage**: Automatically loaded when `ENVIRONMENT=development` or by default

### Production (`.env.production`)

- **Purpose**: Production deployment with PostgreSQL
- **Location**: `backend/.env.production`
- **Database**: PostgreSQL (via Supabase or other provider)
- **Committed**: ❌ No (contains secrets)
- **Usage**: Loaded when `ENVIRONMENT=production`

### Production Example (`.env.production.example`)

- **Purpose**: Template for production configuration
- **Location**: `backend/.env.production.example`
- **Committed**: ✅ Yes (no secrets, uses placeholders)
- **Usage**: Copy to `.env.production` and fill in real values

## Quick Start

### Local Development Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd App
   ```

2. **Create Python virtual environment**

   ```bash
   cd backend
   python -m venv venv

   # Windows
   .\venv\Scripts\activate

   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Verify `.env.development` exists**

   ```bash
   # Should already exist in repository
   ls .env.development
   ```

5. **Run database migrations**

   ```bash
   alembic upgrade head
   ```

6. **Start the backend**
   ```bash
   python run.py
   # or
   uvicorn app.main:app --reload --port 8001
   ```

### Production Deployment

1. **Copy production template**

   ```bash
   cp .env.production.example .env.production
   ```

2. **Set environment variable**

   ```bash
   export ENVIRONMENT=production
   ```

3. **Configure secrets** (choose one method):

   **Option A: Edit `.env.production` file**

   ```bash
   nano .env.production
   ```

   Fill in:

   - `DATABASE_URL` → Your Supabase connection string
   - `JWT_SECRET_KEY` → Generate with `openssl rand -hex 32`
   - `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_KEY`
   - Other API keys as needed

   **Option B: Use environment variables** (recommended for Docker/cloud)

   ```bash
   export DATABASE_URL="postgresql://user:pass@host:5432/db"
   export JWT_SECRET_KEY="your-secret-key-here"
   export SUPABASE_URL="https://your-project.supabase.co"
   # ... other variables
   ```

4. **Run migrations**

   ```bash
   alembic upgrade head
   ```

5. **Start application**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8001
   ```

## Configuration Loading Priority

The application loads configuration in this order (later overrides earlier):

1. **Parent directory `.env`** (lowest priority)
2. **Backend directory `.env`**
3. **Environment-specific file** (`.env.development` or `.env.production`)
4. **OS environment variables** (highest priority)

Example:

```
# If ENVIRONMENT=development:
1. Load backend/.env (if exists)
2. Load backend/.env.development (if exists)
3. Override with OS environment variables

# If ENVIRONMENT=production:
1. Load backend/.env (if exists)
2. Load backend/.env.production (if exists)
3. Override with OS environment variables
```

## Security Validations

The application automatically validates configuration on startup:

### Production Checks

- ❌ **Rejects SQLite** → Must use PostgreSQL
- ❌ **Rejects DEBUG=True** → Must be False
- ❌ **Rejects default JWT secrets** → Must be randomly generated

### Development Checks

- ✅ **Allows SQLite** → Simple local database
- ✅ **Allows DEBUG=True** → Full error traces
- ✅ **Allows simple secrets** → No need for strong keys locally

## Environment Variables Reference

### Required (All Environments)

| Variable         | Development                     | Production            | Description                |
| ---------------- | ------------------------------- | --------------------- | -------------------------- |
| `DATABASE_URL`   | `sqlite:///./utopiahire_dev.db` | `postgresql://...`    | Database connection string |
| `JWT_SECRET_KEY` | `dev-secret-key...`             | `<random-32-bytes>`   | JWT signing key            |
| `OLLAMA_URL`     | `http://localhost:11434`        | `http://ollama:11434` | Ollama API endpoint        |

### Optional

| Variable             | Default                      | Description                  |
| -------------------- | ---------------------------- | ---------------------------- |
| `DEBUG`              | `True` (dev), `False` (prod) | Enable debug mode            |
| `LOG_LEVEL`          | `DEBUG` (dev), `INFO` (prod) | Logging verbosity            |
| `CORS_ORIGINS`       | `http://localhost:5173`      | Allowed frontend origins     |
| `REDIS_URL`          | `None`                       | Redis for caching (optional) |
| `MAX_UPLOAD_SIZE_MB` | `2`                          | Max file upload size         |

## Docker Deployment

### Development (docker-compose.yml)

```yaml
version: "3.8"

services:
  backend:
    build: ./backend
    environment:
      - ENVIRONMENT=development
    volumes:
      - ./backend:/app
      - ./backend/utopiahire_dev.db:/app/utopiahire_dev.db
    ports:
      - "8001:8001"
```

### Production (docker-compose.prod.yml)

```yaml
version: "3.8"

services:
  backend:
    build: ./backend
    environment:
      - ENVIRONMENT=production
      - DATABASE_URL=${DATABASE_URL}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_ANON_KEY=${SUPABASE_ANON_KEY}
      - SUPABASE_SERVICE_KEY=${SUPABASE_SERVICE_KEY}
    env_file:
      - .env.production # Load from file
    ports:
      - "8001:8001"
```

Run with:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Cloud Platform Deployment

### Render.com

1. Create new Web Service
2. Connect GitHub repository
3. Set environment variables in Render dashboard:
   - `ENVIRONMENT=production`
   - `DATABASE_URL=<your-supabase-url>`
   - `JWT_SECRET_KEY=<generate-with-openssl>`
4. Deploy

### Railway.app

1. Create new project from GitHub
2. Add PostgreSQL plugin (or connect Supabase)
3. Set environment variables:
   ```
   ENVIRONMENT=production
   DATABASE_URL=${{DATABASE_URL}}
   JWT_SECRET_KEY=<generate>
   ```
4. Deploy

### Heroku

```bash
heroku create utopiahire-backend
heroku addons:create heroku-postgresql:mini
heroku config:set ENVIRONMENT=production
heroku config:set JWT_SECRET_KEY=$(openssl rand -hex 32)
git push heroku main
```

## Troubleshooting

### "SQLite not allowed in production"

**Cause**: `ENVIRONMENT=production` but `DATABASE_URL` uses SQLite

**Fix**: Set `DATABASE_URL` to PostgreSQL connection string:

```bash
export DATABASE_URL="postgresql://user:pass@host:5432/db"
```

### "JWT_SECRET_KEY must be set to a secure random value"

**Cause**: Using default dev secret in production

**Fix**: Generate and set secure key:

```bash
export JWT_SECRET_KEY=$(openssl rand -hex 32)
```

### "DEBUG must be False in production"

**Cause**: `DEBUG=True` in production environment

**Fix**: Set `DEBUG=False` in `.env.production` or:

```bash
export DEBUG=False
```

### Can't find `.env.development`

**Cause**: File missing from repository

**Fix**: Create from template:

```bash
cp .env.production.example .env.development
# Edit to use SQLite and set DEBUG=True
```

### Configuration not loading

**Check priority**:

1. Verify `ENVIRONMENT` variable: `echo $ENVIRONMENT`
2. Check file exists: `ls -la .env.development`
3. Check file contents: `cat .env.development`
4. Enable debug logging: `export LOG_LEVEL=DEBUG`

## Best Practices

### Development

✅ **DO**:

- Use `.env.development` for local settings
- Commit `.env.development` with safe defaults
- Use SQLite for simplicity
- Set `DEBUG=True` for full error traces

❌ **DON'T**:

- Use production credentials locally
- Commit any file containing real passwords
- Use PostgreSQL unless testing migrations

### Production

✅ **DO**:

- Use environment variables from secrets manager
- Generate strong JWT secret (`openssl rand -hex 32`)
- Use PostgreSQL (via Supabase or managed provider)
- Set `DEBUG=False`
- Use HTTPS for all URLs in `CORS_ORIGINS`
- Enable Redis caching for job feeds
- Monitor logs with proper `LOG_LEVEL=INFO`

❌ **DON'T**:

- Commit `.env.production` file
- Use SQLite
- Use default/weak JWT secrets
- Enable DEBUG in production
- Allow `http://` origins in CORS

## Generating Secure Secrets

### JWT Secret Key

```bash
openssl rand -hex 32
```

### Supabase API Keys

1. Go to Supabase dashboard
2. Project Settings → API
3. Copy `anon` key and `service_role` key

### Database URL

Supabase format:

```
postgresql://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
```

## Migration Between Environments

### From Development to Production

1. **Export database schema**

   ```bash
   # Development (SQLite)
   sqlite3 utopiahire_dev.db .schema > schema.sql
   ```

2. **Run migrations on production**

   ```bash
   export ENVIRONMENT=production
   alembic upgrade head
   ```

3. **Migrate data** (if needed)

   ```bash
   # Export from SQLite
   sqlite3 utopiahire_dev.db .dump > data.sql

   # Import to PostgreSQL (modify schema as needed)
   psql $DATABASE_URL < data.sql
   ```

### Testing Production Config Locally

```bash
# Create local .env.production with test database
cp .env.production.example .env.production

# Edit to use local PostgreSQL
# DATABASE_URL=postgresql://localhost/utopiahire_test

# Test production mode
export ENVIRONMENT=production
python run.py
```

## Support

For issues:

1. Check logs: `tail -f logs/utopiahire.log`
2. Verify configuration: `python -c "from app.core.config import get_settings; print(get_settings())"`
3. Test database connection: `python backend/check_db.py`
4. Open issue on GitHub with logs

## Summary

- **Development**: `.env.development` with SQLite (committed)
- **Production**: `.env.production` with PostgreSQL (not committed)
- **Security**: Automatic validation rejects unsafe production configs
- **Flexibility**: Environment variables override file settings
- **Simplicity**: Zero configuration needed for local development
