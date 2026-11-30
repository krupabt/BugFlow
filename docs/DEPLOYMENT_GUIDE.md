# BugFlow – Deployment & Setup Guide

This guide covers environment configuration, PostgreSQL database setup, dependency installation, and running the BugFlow application.

---

## 1. System Prerequisites

- **Operating System:** Windows 10/11, Linux, or macOS
- **Python:** 3.12+
- **Node.js & npm:** Node.js 20+ and npm 10+
- **Database:** PostgreSQL 17 (listening on port `5432`)

---

## 2. Environment Variable Configuration

BugFlow reads configuration from `backend/.env` using `python-dotenv`. **Never commit `.env` to version control or expose secret keys in frontend code.**

1. Copy the template file:
   ```powershell
   Copy-Item backend\.env.example backend\.env
   ```
2. Configure the variables in `backend/.env`:

| Variable | Description | Example / Default |
| :--- | :--- | :--- |
| `DB_USER` | PostgreSQL username | `postgres` |
| `DB_PASSWORD` | PostgreSQL password | `<your_postgres_password>` |
| `DB_HOST` | PostgreSQL host | `localhost` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `DB_NAME` | Target database name | `bugflow_db` |
| `SECRET_KEY` | Flask session signing key | `<random_secure_string>` |
| `JWT_SECRET_KEY` | JWT signing secret | `<random_secure_string>` |
| `JWT_ACCESS_TOKEN_EXPIRES_HOURS` | Token lifetime in hours | `24` |
| `PORT` | Backend API port | `5000` |
| `CORS_ORIGIN` | Allowed frontend origin | `http://localhost:5173` |
| `GITHUB_TOKEN` | GitHub PAT (`repo`, `workflow` scopes) | `<optional_github_pat>` |
| `GITHUB_OWNER` | GitHub repository owner | `krupabt` |
| `GITHUB_REPO` | GitHub repository name | `BugFlow` |
| `GITHUB_WEBHOOK_SECRET` | HMAC-SHA256 webhook secret | `<optional_webhook_secret>` |
| `GITHUB_ENCRYPTION_KEY` | Fernet AES key for token encryption | `<optional_fernet_key>` |

---

## 3. PostgreSQL Database Setup

1. Ensure the PostgreSQL 17 service is running on `localhost:5432`.
2. Create the `bugflow_db` database if it does not already exist:
   ```sql
   CREATE DATABASE bugflow_db;
   ```
3. Run the database verification and table synchronization script:
   ```powershell
   python scripts/test_db_connection.py
   ```
   This verifies the SQLAlchemy connection, creates any missing tables across all 16 models, and reports the current schema.
4. *(Optional)* Apply performance B-tree indexes on `issues` and `sprints`:
   ```powershell
   python scripts/migrate_performance_indexes.py
   ```

---

## 4. Installing Dependencies

### Backend (Python Flask)
```powershell
pip install -r backend/requirements.txt
```

### Frontend (React + Vite)
```powershell
cd frontend
npm install
cd ..
```

---

## 5. Starting the Application

### Automated Startup (Windows)
Run the included batch script to launch both backend and frontend servers:
```powershell
.\start_bugflow.bat
```
To stop the servers:
```powershell
.\stop_bugflow.bat
```

### Manual Startup
1. **Start Backend API (`http://localhost:5000`):**
   ```powershell
   python backend/run.py
   ```
   Verify health at `http://localhost:5000/api/health`.
2. **Start Frontend Dev Server (`http://localhost:5173`):**
   ```powershell
   cd frontend
   npm run dev -- --host
   ```
   Vite proxies `/api/*` requests directly to `http://127.0.0.1:5000` as configured in `frontend/vite.config.js`.

---

## 6. Production Build & CI/CD

### Frontend Production Build
```powershell
cd frontend
npm run build
```
Compiled static assets are generated in `frontend/dist/`.

### GitHub Actions CI Pipeline
The repository includes `.github/workflows/ci.yml`, which automatically runs:
- Backend dependency installation and `pytest` API verification
- Frontend production build (`npm run build`)
- Test artifact upload (`test-results/junit.xml`)
