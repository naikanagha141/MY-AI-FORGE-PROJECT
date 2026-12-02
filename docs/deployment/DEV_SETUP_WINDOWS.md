# AI-FORGE — Windows 11 Native Local Setup Guide (No Docker / No Cloud)

Follow these exact PowerShell steps from `C:\Users\naika\MY-AI-FORGE-PROJECT`.

---

## 1. Install Native Prerequisites (One-Time)

1. **PostgreSQL 16 (native Windows service) + `pgvector`:**
   ```powershell
   winget install PostgreSQL.PostgreSQL.16
   ```
   After installation, ensure `C:\Program Files\PostgreSQL\16\bin` is in your `PATH`, install `pgvector` for Windows PostgreSQL 16, and create the `aiforge` role & database:
   ```powershell
   psql -U postgres -c "CREATE USER aiforge WITH PASSWORD 'aiforge_dev_password';"
   psql -U postgres -c "CREATE DATABASE aiforge OWNER aiforge;"
   psql -U postgres -d aiforge -c "CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS pgcrypto;"
   ```

2. **Install `uv` (recommended Python 3.12 manager):**
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
   *(Using `uv` with Python 3.12 avoids wheel compilation errors on your global Python 3.14.4.)*

---

## 2. Configure Environment & Run Backend (FastAPI + Alembic + Built-in Outbox Worker)

```powershell
cd C:\Users\naika\MY-AI-FORGE-PROJECT
Copy-Item .env.example .env

cd C:\Users\naika\MY-AI-FORGE-PROJECT\backend
uv python install 3.12
uv venv --python 3.12
.\.venv\Scripts\Activate.ps1
uv pip install -e ".[dev]"

alembic upgrade head
pytest -v
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify live PostgreSQL + Local Storage + Background Outbox Worker readiness in a second PowerShell window:
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/live
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/ready
```

---

## 3. Install & Start Frontend (Next.js)

```powershell
cd C:\Users\naika\MY-AI-FORGE-PROJECT\frontend
npm install
npm run typecheck
npm run dev
```

Open `http://localhost:3000/register` in your browser.
