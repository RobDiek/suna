# Setup auf einem anderen Linux-PC übertragen

Anleitung, um das komplette Suna-Setup (Code, Keys, Konfiguration) auf einen anderen Linux-Rechner zu übertragen und dort zu starten.

---

## 1. Auf dem **aktuellen Rechner** (Quelle)

### 1.1 Was übertragen?

- **Repository:** komplett (per Git oder Kopie).
- **Secrets/Keys:** liegen nur in **nicht versionierten** Dateien – die musst du explizit mitnehmen.

### 1.2 Env-Dateien sichern (wichtig)

Diese Dateien stehen in `.gitignore` und werden **nicht** mit `git push` übertragen. Du musst sie separat kopieren:

| Datei | Inhalt |
|-------|--------|
| `backend/.env` | Datenbank, Redis, Stripe, Supabase Service Role, LLM-Keys (OpenAI/Anthropic/Bedrock/OpenRouter), Sentry, ENV_MODE, etc. |
| `apps/frontend/.env` oder `apps/frontend/.env.local` | NEXT_PUBLIC_* (Supabase URL/Anon Key, Backend URL, Sentry DSN, PostHog, etc.) |

**Sicher kopieren (Beispiele):**

```bash
# Variante A: Nur Env-Dateien per SCP auf den neuen Rechner kopieren
scp backend/.env user@NEW_LINUX_IP:/path/to/suna/backend/
scp apps/frontend/.env.local user@NEW_LINUX_IP:/path/to/suna/apps/frontend/

# Variante B: Env-Dateien in ein verschlüsseltes Archiv packen (z.B. Passwort-geschützt)
tar cvf - backend/.env apps/frontend/.env.local 2>/dev/null | gpg -c -o suna-env-backup.tar.gpg
# suna-env-backup.tar.gpg dann per USB/SCP auf den neuen Rechner; dort: gpg -d suna-env-backup.tar.gpg | tar xvf -
```

### 1.3 Code übertragen

**Option A – Git (empfohlen):** Auf dem neuen Rechner nur klonen; Keys kommen aus den kopierten `.env`-Dateien.

```bash
# Auf dem neuen Rechner später:
git clone <DEIN_REPO_URL> suna
cd suna
# Dann backend/.env und apps/frontend/.env.local wie oben einfügen
```

**Option B – Vollständige Kopie (inkl. .env, wenn vorhanden):**

```bash
# Von altem Rechner (von außerhalb des Repos):
rsync -avz --exclude 'node_modules' --exclude '.venv' --exclude '.next' \
  /path/to/suna/ user@NEW_LINUX_IP:/path/to/suna/
# Env-Dateien werden mit übertragen, wenn sie existieren
```

---

## 2. Auf dem **neuen Linux-PC** (Ziel)

### 2.1 Voraussetzungen installieren

- **Git** (für Clone)
- **Docker + Docker Compose** (für Redis, optional für Backend/Frontend)
- **Node.js 20** (z.B. über [nvm](https://github.com/nvm-sh/nvm) oder Paketmanager)
- **pnpm:** `npm install -g pnpm`
- **Python 3.11+** und **uv:**  
  https://github.com/astral-sh/uv#installation  
  (z.B. `curl -LsSf https://astral.sh/uv/install.sh | sh`)

Optional (für gleiche Versionen wie im Projekt): **mise** – dann im Repo `mise install` ausführen (laut `mise.toml`: Node 20, Python 3.11.10, uv).

### 2.2 Repository und Env-Dateien anlegen

```bash
# Wenn per Git geklont:
cd /path/to/suna

# Env-Dateien von der Quelle hierher kopieren (siehe 1.2):
# - backend/.env
# - apps/frontend/.env.local (oder .env)
```

Stelle sicher, dass **keine** dieser Dateien aus dem Git-Repo stammt (sie sind ignoriert). Prüfen:

```bash
ls -la backend/.env apps/frontend/.env.local 2>/dev/null || ls -la apps/frontend/.env 2>/dev/null
```

### 2.3 Backend-Umgebung

```bash
cd backend
uv sync
```

Falls du **keine** `.env` aus der Quelle hast: `cp .env.example .env` und alle Werte (Datenbank, Redis, Stripe, Supabase, LLM-Keys, Sentry, etc.) manuell eintragen.

### 2.4 Redis starten (für Backend)

Aus dem **backend**-Verzeichnis:

```bash
cd backend
docker compose up -d redis
```

Prüfen: `docker compose ps` → Redis sollte laufen.

### 2.5 Datenbank-Migrationen (einmalig)

Wenn die DB auf dem neuen Rechner noch nicht migriert wurde (gleiche Supabase-Instanz = meist schon erledigt):

```bash
cd backend
uv run python apply_migrations.py
```

Bei Fehlern (z. B. „policy already exists“) können einzelne Migrationen manuell ausgeführt werden (siehe z. B. `docs` oder vorherige Anleitungen zu conversation_analytics / storage buckets).

### 2.6 Backend starten

```bash
cd backend
uv run python api.py
```

Läuft im Vordergrund; für Dauerbetrieb z. B. mit `systemd` oder in einer `screen`/`tmux`-Session.

### 2.7 Frontend-Umgebung und starten

In einem **zweiten Terminal**:

```bash
cd apps/frontend
pnpm install
pnpm run dev
```

Frontend: **http://localhost:3000**  
Backend-API: **http://localhost:8000**

---

## 3. Checkliste: Wichtige Keys / Env-Variablen

Damit auf dem neuen Rechner alles funktioniert, sollten in **backend/.env** und **apps/frontend/.env** (bzw. `.env.local`) mindestens folgende gesetzt sein (Namen können je nach Config leicht abweichen):

### Backend (`backend/.env`)

- `DATABASE_URL` oder `DATABASE_POOLER_URL` – Supabase Postgres
- `REDIS_HOST`, `REDIS_PORT` (z. B. `localhost`, `6379`) – wenn Redis lokal läuft
- `ENV_MODE` – z. B. `local` oder `staging`
- `SENTRY_DSN` – optional, für Fehlerberichte
- Supabase: Service-Role oder Anon-Key, je nachdem was der Backend-Code erwartet
- LLM/API-Keys (z. B. `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, Bedrock/OpenRouter – je nach `MAIN_LLM`)
- Stripe (z. B. Secret Key, Webhook Secret) – wenn Billing genutzt wird
- `KORTIX_ADMIN_API_KEY` – falls verwendet
- Weitere Keys, die in `core/utils/config.py` (Configuration) als Umgebungsvariablen gelesen werden

### Frontend (`apps/frontend/.env` oder `.env.local`)

- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `NEXT_PUBLIC_BACKEND_URL` – z. B. `http://localhost:8000/v1` für lokales Backend
- `NEXT_PUBLIC_URL` – z. B. `http://localhost:3000`
- `NEXT_PUBLIC_SENTRY_DSN` – optional
- Optional: PostHog, GTM, Google Client ID, etc.

---

## 4. Optional: Alles mit Docker Compose

Wenn du Backend und Frontend ebenfalls in Docker laufen lassen willst (nicht nur Redis):

```bash
cd backend
# .env muss existieren (env_file: .env in docker-compose.yml)
docker compose up -d redis api
# Frontend ggf. separat (eigenes Dockerfile/Compose oder lokal mit pnpm)
```

Details siehe `backend/README.md` (Docker-Abschnitt).

---

## 5. Kurzfassung: Ablauf auf dem neuen Linux-PC

1. Code holen (Clone oder rsync) und in `backend/.env` sowie `apps/frontend/.env.local` alle Keys aus der Quelle eintragen.
2. Voraussetzungen: Docker, Node 20, pnpm, Python 3.11+, uv.
3. `backend`: `uv sync`, `docker compose up -d redis`, ggf. `uv run python apply_migrations.py`, dann `uv run python api.py`.
4. `apps/frontend`: `pnpm install`, `pnpm run dev`.
5. Prüfen: Frontend unter http://localhost:3000, Backend unter http://localhost:8000 (z. B. /v1/health).

Wenn du willst, können wir als Nächstes eine minimale `backend/.env.example` mit allen Variablennamen (ohne Werte) ergänzen, damit du auf dem neuen Rechner nichts vergisst.
