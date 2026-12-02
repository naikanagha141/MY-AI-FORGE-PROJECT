# AI-FORGE — Windows 11 Local Development Setup Guide

Follow these exact PowerShell steps from `C:\Users\naika\MY-AI-FORGE-PROJECT`.

---

## 1. Install Missing Prerequisites (One-Time)

1. **Docker Desktop + WSL2** (runs PostgreSQL 16 + `pgvector`, Redis 7, and MinIO):
   ```powershell
   wsl --install
   winget install Docker.DockerDesktop
   ```
   Restart Windows if prompted, then launch **Docker Desktop** and wait until the engine says **Running**.

2. **Install `uv` (recommended Python 3.12 environment manager)**:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
   *(Note: Your machine has Python 3.14.4 installed and a Windows Store `python.exe` stub in `WindowsApps`. Using `uv` with Python 3.12 avoids wheel build errors for PyTorch, LangGraph, and scikit-learn.)*

---

## 2. Configure Environment & Start Infrastructure

```powershell
cd C:\Users\naika\MY-AI-FORGE-PROJECT
Copy-Item .env.example .env
docker compose -f infrastructure/docker/docker-compose.yml up -d
```

Verify containers are healthy:
```powershell
docker compose -f infrastructure/docker/docker-compose.yml ps
```
Expected: `aiforge-postgres`, `aiforge-redis`, and `aiforge-minio` all show `healthy`.

---

## 3. Set Up & Run Backend (FastAPI + Alembic + Taskiq)

```powershell
cd C:\Users\naika\MY-AI-FORGE-PROJECT\backend
uv python install 3.12
uv venv --python 3.12
.\.venv\Scripts\Activate.ps1
uv pip install -e ".[dev]"
```

Run database migrations:
```powershell
alembic upgrade head
```

Start the FastAPI server:
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify health & live DB/Redis connectivity in another PowerShell window:
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/live
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/ready
```

Start the Taskiq async background worker (in a separate terminal):
```powershell
cd C:\Users\naika\MY-AI-FORGE-PROJECT\backend
.\.venv\Scripts\Activate.ps1
taskiq worker app.core.broker:broker
```

Run tests:
```powershell
pytest -v
```
