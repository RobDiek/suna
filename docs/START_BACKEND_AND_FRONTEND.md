# Backend und Frontend starten (aktueller Stand)

Diese Anleitung beschreibt genau, wie Backend und Frontend gestartet werden, damit alles wie gewohnt funktioniert (inkl. neue Threads, Free-Tier-Setup, OpenRouter, Daytona optional).

---

## Übersicht

| Komponente | Wie starten | Port | URL |
|------------|-------------|------|-----|
| **Redis** | Mit Backend per Docker Compose | 6379 | – |
| **Backend** | Docker Compose | 8000 | http://localhost:8000/v1 |
| **Frontend** | Lokal mit pnpm (nicht im Container) | 3000 | http://localhost:3000 |

Das Frontend läuft für die Entwicklung **lokal**, damit du Code- und Env-Änderungen sofort siehst und keine Konflikte mit dem Container-Setup hast.

---

## 1. Voraussetzungen

### Backend: `backend/.env`

Die Datei **`backend/.env`** muss existieren und die nötigen Werte enthalten. Orientiere dich an **`backend/.env.example`**.

**Pflicht (Minimal-Setup):**

```bash
# Datenbank (Supabase Pooler, IPv4-kompatibel)
DATABASE_URL=postgresql://postgres.PROJECT_REF:PASSWORD@aws-0-eu-central-1.pooler.supabase.com:6543/postgres

# Supabase
SUPABASE_URL=https://DEIN-PROJECT.supabase.co
SUPABASE_ANON_KEY=...
SUPABASE_SERVICE_ROLE_KEY=...
SUPABASE_JWT_SECRET=...

# Redis – wenn Backend in Docker läuft (empfohlen)
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_SSL=False

# Umgebung
ENV_MODE=local
LOG_LEVEL=DEBUG
WORKERS=1
```

**Wichtig:**  
- **Backend in Docker** → `REDIS_HOST=redis` (Service-Name im Compose-Netz).  
- **Backend nur lokal** (z. B. `uv run` auf dem Host) → `REDIS_HOST=127.0.0.1`, und Redis muss auf dem Host oder per Port 6379 erreichbar sein.

**Für volle Funktionalität (Agent, Sandbox):**

```bash
# OpenRouter (Agent-Antworten)
OPENROUTER_API_KEY=sk-or-v1-...
OPENROUTER_API_BASE=https://openrouter.ai/api/v1

# Daytona (Sandbox/IDE pro Projekt, optional)
DAYTONA_API_KEY=...
DAYTONA_SERVER_URL=https://app.daytona.io/api
DAYTONA_TARGET=eu
```

**CORS (wenn Frontend unter IP erreichbar ist):**

```bash
ADDITIONAL_CORS_ORIGINS=http://80.75.218.48:3000,http://80.75.218.48:3002
```

Ersetze die IP/Ports durch deine Frontend-URL(s).

### Frontend: `apps/frontend/.env.local`

Für lokales Frontend brauchst du **`apps/frontend/.env.local`** (oder die Werte aus `.env.example`):

```bash
NEXT_PUBLIC_ENV_MODE=dev
NEXT_PUBLIC_SUPABASE_URL=https://DEIN-PROJECT.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=...
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000/v1
NEXT_PUBLIC_URL=http://localhost:3000
NEXT_PUBLIC_FORCE_LOCALHOST=true
```

Wenn du das Frontend unter einer anderen Adresse erreichst (z. B. IP), setze `NEXT_PUBLIC_URL` und ggf. `NEXT_PUBLIC_BACKEND_URL` entsprechend (und CORS im Backend wie oben).

### Abhängigkeiten (einmalig)

```bash
cd /root/suna
pnpm install
```

---

## 2. Start-Reihenfolge

### Schritt 1: Redis + Backend (Docker)

Im Projektroot:

```bash
cd /root/suna
docker compose up -d redis backend
```

- `redis` startet zuerst und wird per Healthcheck als „healthy“ gemeldet.
- `backend` startet danach und nutzt die gemountete `backend/.env` (inkl. `REDIS_HOST=redis`).

**Prüfen:**

```bash
# Backend erreichbar
curl -s http://localhost:8000/v1/health

# Optional: Redis (von Host aus, wenn Port 6379 gemappt ist)
redis-cli -p 6379 ping
# Erwartung: PONG
```

### Schritt 2: Frontend (lokal)

In einem **eigenen Terminal**:

```bash
cd /root/suna
PORT=3000 pnpm --filter Kortix run dev:webpack
```

- **Warum `dev:webpack`?** Mit `pnpm dev` (Turbopack) kann in manchen Setups „Next.js package not found“ auftreten. `dev:webpack` nutzt Webpack und läuft stabil.
- **Warum `PORT=3000`?** Damit das Frontend garantiert auf Port 3000 läuft (falls schon etwas anderes einen Port belegt, siehst du sonst 3001).

**Alternativ aus dem Frontend-Verzeichnis:**

```bash
cd /root/suna/apps/frontend
PORT=3000 pnpm run dev:webpack
```

Warten, bis in der Konsole z. B. steht:

```text
✓ Ready in X.Xs
- Local:    http://localhost:3000
- Network:  http://...
```

### Schritt 3: Im Browser öffnen

- **Frontend:** http://localhost:3000 (oder die angezeigte Network-URL)
- **Backend-API:** http://localhost:8000/v1 (z. B. für Health: `/v1/health`)

---

## 3. Kurz-Checkliste

1. **`backend/.env`** vorhanden, mit `REDIS_HOST=redis`, Supabase- und ggf. OpenRouter/Daytona-Keys.
2. **`apps/frontend/.env.local`** vorhanden, mit `NEXT_PUBLIC_BACKEND_URL`, `NEXT_PUBLIC_URL`, Supabase-Anon-Key.
3. **`docker compose up -d redis backend`** ausgeführt, Backend antwortet auf `http://localhost:8000/v1/health`.
4. **Frontend** mit `PORT=3000 pnpm --filter Kortix run dev:webpack` gestartet, läuft auf http://localhost:3000.

Danach sollten neue Chats (Threads), Free-Tier-Initialisierung und Agent-Antworten (mit gesetztem OpenRouter-Key) funktionieren.

---

## 4. Nützliche Befehle

### Backend neu bauen/starten (nach Code- oder .env-Änderungen)

```bash
cd /root/suna
docker compose up -d --build backend
```

### Nur Backend neustarten (ohne Rebuild)

```bash
docker compose restart backend
```

### Logs ansehen

```bash
docker compose logs -f backend
docker compose logs -f redis
```

### Alles stoppen

```bash
docker compose down
```

Frontend beenden: im Frontend-Terminal **Ctrl+C**.

---

## 5. Optionen

### Dev-Sign-in („Login überspringen“)

Wenn du im Frontend den Dev-Sign-in nutzt, muss das Backend laufen und in Supabase ein Nutzer angelegt werden. Siehe **`apps/frontend/DEV_SIGNIN.md`** und **`apps/frontend/QUICK_START_DEV_SIGNIN.md`**.

### Frontend unter fester IP (z. B. im LAN)

- Im Frontend: `NEXT_PUBLIC_URL=http://80.75.218.48:3000` (deine IP/Port).
- Im Backend: `ADDITIONAL_CORS_ORIGINS=http://80.75.218.48:3000,...`.
- Auth-Callback und Redirects nutzen dann diese URL.

### Backend komplett lokal (ohne Docker)

Wenn du Backend und Redis nur auf dem Host startest:

- Redis lokal starten (z. B. `redis-server` oder Redis in Docker nur für Redis).
- In **`backend/.env`**: `REDIS_HOST=127.0.0.1`.
- Backend starten, z. B.:  
  `cd backend && uv run uvicorn api:app --host 0.0.0.0 --port 8000`

Frontend startest du weiter wie unter Abschnitt 2, Schritt 2.

---

## 6. Typische Fehler

| Fehler | Ursache | Lösung |
|--------|---------|--------|
| **Redis connection failed: 127.0.0.1:6379** | Backend in Docker, aber `.env` hat `REDIS_HOST=127.0.0.1` | In `backend/.env`: `REDIS_HOST=redis` setzen, Backend neustarten. |
| **Thread not found** | Alte Backend-Version oder Thread noch nicht in DB | Backend mit aktuellem Code neu bauen/starten (`docker compose up -d --build backend`). Beim Start erscheint im Log z. B. `✅ [START_AGENT] Thread/Project/Run in DB`. |
| **Failed to initialize free tier** | Redis für Backend nicht erreichbar | Wie oben: `REDIS_HOST=redis` bei Docker-Backend; Redis-Container läuft (`docker compose ps`). |
| **Next.js package not found** (Turbopack) | Turbopack in dem Setup fehlerhaft | Frontend mit `pnpm run dev:webpack` starten statt `pnpm dev`. |
| **CORS-Fehler** | Frontend-Origin nicht in CORS | In `backend/.env`: `ADDITIONAL_CORS_ORIGINS=http://DEINE-FRONTEND-URL` (kommagetrennt bei mehreren). |

---

*Stand: Dokumentation entspricht dem aktuellen Verhalten von Backend (Docker) und Frontend (lokal, pnpm dev:webpack).*
