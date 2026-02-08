# 🐳 Docker Startup Guide - Full Stack

Complete Docker setup with all environment variables for Backend + Frontend + Redis.

**→ Detaillierte Schritt-für-Schritt-Anleitung (aktueller Stand): [docs/START_BACKEND_AND_FRONTEND.md](docs/START_BACKEND_AND_FRONTEND.md)**

## Quick Start

```bash
cd /root/suna
docker compose up -d
```

Then access:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/v1
- **Redis**: localhost:6379

## ⚠️ Prerequisites

**Backend requires a `.env` file at `/root/suna/backend/.env` with:**

```bash
# Required - Get from your Supabase project
SUPABASE_URL="https://your-project.supabase.co"
SUPABASE_ANON_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
SUPABASE_SERVICE_ROLE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
SUPABASE_JWT_SECRET="your-jwt-secret-from-supabase"
DATABASE_URL="postgresql://user:password@host:6543/postgres"

# Required - Get from OpenAI API
OPENAI_API_KEY="sk-..."

# Optional - For logging and performance
LOG_LEVEL="DEBUG"
WORKERS="16"
TIMEOUT="75"
```

## Frontend Environment Variables

The frontend is automatically configured with:

| Variable | Value |
|----------|-------|
| `NEXT_PUBLIC_ENV_MODE` | `staging` |
| `NEXT_PUBLIC_SUPABASE_URL` | `https://fioikosbsdqsabzpwmnb.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | (from .env.local) |
| `NEXT_PUBLIC_BACKEND_URL` | `http://localhost:8000/v1` |
| `NEXT_PUBLIC_URL` | `http://localhost:3000` |
| `NEXT_PUBLIC_DISABLE_MOBILE_ADVERTISING` | `true` |
| `NEXT_PUBLIC_FORCE_LOCALHOST` | `true` |

## Docker Compose Commands

### Start Services
```bash
cd /root/suna
docker compose up -d
```

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f redis
```

### Stop Services
```bash
docker compose down
```

### Full Cleanup (remove volumes)
```bash
docker compose down -v
```

### Rebuild from Scratch
```bash
docker compose down
docker compose up -d --build
```

## Health Checks

Check if services are running:

```bash
# Backend health
curl http://localhost:8000/v1/health

# Frontend (should return HTML)
curl -s http://localhost:3000 | head -20

# Redis
redis-cli -p 6379 ping
# Should return: PONG
```

## Docker Run Commands (Alternative)

If you prefer individual docker run commands:

### 1. Redis
```bash
docker run -d --name suna-redis \
  -p 6379:6379 \
  redis:8-alpine
```

### 2. Backend
```bash
docker run -d --name suna-backend \
  -p 8000:8000 \
  --env-file /root/suna/backend/.env \
  -e REDIS_HOST=host.docker.internal \
  -e REDIS_PORT=6379 \
  -e LOG_LEVEL=DEBUG \
  ghcr.io/suna-ai/suna-backend:latest
```

### 3. Frontend
```bash
docker run -d --name suna-frontend \
  -p 3000:3000 \
  -e NEXT_PUBLIC_ENV_MODE=staging \
  -e NEXT_PUBLIC_DISABLE_MOBILE_ADVERTISING=true \
  -e NEXT_PUBLIC_SUPABASE_URL=https://fioikosbsdqsabzpwmnb.supabase.co \
  -e NEXT_PUBLIC_SUPABASE_ANON_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZpb2lrb3Nic2Rxc2FienB3bW5iIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzA1MDE2ODMsImV4cCI6MjA4NjA3NzY4M30.a4kKX5du5iDhar1DKPCXE6V2u8WdkcYSN3InPLZqYoE" \
  -e NEXT_PUBLIC_BACKEND_URL=http://localhost:8000/v1 \
  -e NEXT_PUBLIC_URL=http://localhost:3000 \
  -e NEXT_PUBLIC_FORCE_LOCALHOST=true \
  ghcr.io/suna-ai/suna-frontend:latest
```

## Nach Code-Änderungen

### Backend (API / Agent-Run / Stream)
Nach Änderungen an `backend/core/agents/api.py` oder verwandten Modulen **Backend neu starten**, damit die Änderungen aktiv werden:

```bash
docker compose up -d --build backend
# oder nur neu starten (ohne Rebuild):
docker compose restart backend
```

Ohne Neustart können z. B. Fixes für „Worker run not found“ oder synchrone DB-Writes nicht greifen.

### Frontend (schneller Dev-Server mit Turbopack)
Für schnelle Ladezeiten im Dev **immer** den Script-Befehl nutzen (aktiviert Turbopack):

```bash
cd apps/frontend && pnpm dev
```

Nicht `npx next dev` ohne Flag – das nutzt Webpack und ist spürbar langsamer. Bei Bedarf Webpack-Dev: `pnpm run dev:webpack`.

---

## Troubleshooting

### Backend container won't start
- Check if `/root/suna/backend/.env` exists and has all required variables
- View logs: `docker compose logs -f backend`
- Redis must be healthy first

### Frontend can't connect to backend
- Ensure `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000/v1` is set
- Backend must be running: `curl http://localhost:8000/v1/health`

### Port already in use
```bash
# Kill process using port
lsof -i :3000   # Frontend
lsof -i :8000   # Backend
lsof -i :6379   # Redis

# Or use different ports in docker-compose.yml
```

### Redis connection refused
- Check Redis is running: `docker compose ps`
- Verify Redis is healthy: `redis-cli -p 6379 ping`

### „Thread not found“ (404)
- **Thread-Erstellung** passiert in der DB (Supabase), unabhängig von OpenRouter/Daytona. Der Thread wird beim ersten Agent-Start synchron angelegt.
- **Backend-Logs prüfen:** Beim 404 erscheint jetzt z. B. `[THREADS] Thread not found: thread_id=...`. Wenn direkt danach `✅ [START_AGENT] Thread/Project/Run in DB` fehlt, schlägt die Thread-Erstellung vor dem Response fehl (z. B. `ensure_user_account` oder DB-FK).
- **API-Keys in `backend/.env`:**
  - **OPENROUTER_API_KEY:** nötig, damit Agent-Antworten über OpenRouter laufen (viele Modelle). Ohne Key nur Modelle mit eigenem Key (z. B. OpenAI). Key: https://openrouter.ai/keys
  - **DAYTONA_API_KEY**, **DAYTONA_SERVER_URL**, **DAYTONA_TARGET:** nur für Sandbox/IDE pro Projekt. Ohne Keys wird **kein** Sandbox auf Daytona erzeugt – der **Thread wird trotzdem** in der DB angelegt. Wenn „auf Daytonas Seite“ nichts erscheint: Keys prüfen (Dashboard); Thread/DB sind davon getrennt.
- **Dev-Sign-in:** Nutzer aus Admin/Dev-Sign-in brauchen einen Eintrag in `basejump.accounts`. Das Backend legt ihn bei Bedarf an (`ensure_user_account`). Wenn das fehlschlägt, kommt 500 statt 404; dann DB-Rechte/Schema prüfen.

## Architecture

```
┌─────────────────────────────────────────────┐
│          Docker Network (bridge)             │
├─────────────────────────────────────────────┤
│                                              │
│  ┌──────────────┐  ┌──────────────┐        │
│  │   Frontend   │  │   Backend    │        │
│  │ :3000        │  │  :8000       │        │
│  └──────────────┘  └──────────────┘        │
│         │                 │                  │
│         └─────────────────┘                 │
│                 │                            │
│         ┌───────▼────────┐                  │
│         │     Redis      │                  │
│         │   :6379        │                  │
│         └────────────────┘                  │
│                                              │
└─────────────────────────────────────────────┘
         │
         │ HTTP/WebSocket
         │
    External Access
   (Your Machine)
```

## Next Steps

1. ✅ Create `/root/suna/backend/.env` with all required variables
2. ✅ Run `docker compose up -d`
3. ✅ Visit http://localhost:3000
4. ✅ Test dev signin: `./dev-signin.sh test@example.com`

## Service Specifications

| Service | Port | Image | Health Check |
|---------|------|-------|--------------|
| Frontend | 3000 | `node:22-slim` | HTTP GET / |
| Backend | 8000 | `python:3.11` | HTTP GET /v1/health |
| Redis | 6379 | `redis:8-alpine` | PING command |

---

Happy containerizing! 🚀
