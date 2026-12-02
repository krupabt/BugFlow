# BugFlow — Intelligent Software Defect and Issue Tracking System

> **Tagline:** Issue & Bug Tracker — Better tracking. Faster resolution.

BugFlow is a full-stack software defect tracking, sprint management, analytics, and DevOps integration platform built with **React.js (Vite)**, **Python Flask**, **PostgreSQL 17**, **GitHub REST API v3**, and **GitHub Actions CI/CD**.

---

## 1. Project Overview & Objectives

BugFlow provides software engineering teams with an end-to-end defect lifecycle management system backed by real relational data, role-based access control (RBAC), machine-learning resolution assistance, and live repository & pipeline observability.

### Core Objectives
- **Centralized Defect Lifecycle Management:** Track bugs from creation and triage through development, QA verification, resolution, and closure.
- **Role-Based Workspaces:** Provide tailored dashboards, permissions, and scoped views for **Admin**, **Project Manager**, **Developer**, and **Tester** roles.
- **Agile Sprint & Backlog Planning:** Organize work into time-boxed sprints, manage product backlogs, and track sprint completion metrics.
- **Data-Driven Quality Analytics:** Compute resolution rates, average resolution times, severity distributions, and project health indicators directly from PostgreSQL.
- **Real DevOps Integration:** Connect directly to GitHub repositories (`krupabt/BugFlow`), link commits to defects, inspect unified diffs, and monitor GitHub Actions CI/CD runs.

---

## 2. Main Features

- **JWT Authentication & RBAC:** Secure Scrypt password hashing, JWT bearer token sessions, and server-enforced permissions for 4 distinct user roles.
- **Role-Specific Dashboards:** Dynamic summary cards, compact Kanban previews, recent comments/attachments, and non-blocking DevOps status widgets.
- **Issue Management:** Paginated issue explorer (735+ tracked issues), multi-criteria filtering, slide-out detail panel, full detail view, file attachments, threaded comments, and complete status audit history.
- **Intelligent Resolution Assistant:** Scikit-learn TF-IDF + cosine similarity engine (`POST /api/assistant/similar`) recommending resolutions from historical defects.
- **Sprint & Backlog Management:** 48+ tracked sprints, sprint lifecycle transitions (`Planned` → `Active` → `Completed`), and backlog assignment.
- **Analytics & Reporting:** Cross-project health overview, detailed age/module breakdowns, Recharts visualizations, and client-side PDF report export (`jsPDF`).
- **GitHub Integration:** Live repository status, branch selector, commit history, issue-commit linking (`BUG-XXXXX`), unified diff viewer modal, and HMAC-SHA256 webhook receiver.
- **CI/CD Pipeline Dashboard:** Real GitHub Actions workflow status, run history, execution metrics, and on-demand local `pytest` runner with JUnit XML reporting.

---

## 3. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite 8, React Router DOM 7, Recharts 3, Lucide React, jsPDF 4 |
| **Backend** | Python 3.12, Flask 3, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-Cors, Werkzeug |
| **Database** | PostgreSQL 17 (`bugflow_db`), SQLAlchemy 2.0 ORM, 13 B-tree performance indexes |
| **ML / Analytics** | Scikit-learn (TF-IDF + Cosine Similarity), Pandas |
| **DevOps & Security** | GitHub REST API v3, GitHub Actions, Cryptography (Fernet AES), HMAC-SHA256 |
| **Testing** | Pytest, custom integration/security/benchmark Python verification suites, Postman |

---

## 4. System Architecture

```text
┌──────────────────────────────┐
│   React 19 + Vite Frontend   │  (Port 5173)
│  SWR Cache + Lazy Code Split │
└──────────────┬───────────────┘
               │ HTTP/REST + JWT (/api/* proxy)
┌──────────────▼───────────────┐
│     Python Flask Backend     │  (Port 5000)
│ 12 Modular API Blueprints    │
│ RBAC + Fernet + TTL Caching  │
└──────┬───────────────┬───────┘
       │               │
┌──────▼──────┐ ┌──────▼───────────────────┐
│ PostgreSQL  │ │ GitHub REST API v3 &     │
│ 17 Database │ │ GitHub Actions Workflows │
│ (16 Tables) │ │ (krupabt/BugFlow)        │
└─────────────┘ └──────────────────────────┘
```

### Repository Structure
```text
D:\Bug Flow
├── .github/workflows/ci.yml      # GitHub Actions CI pipeline
├── backend/
│   ├── app.py                    # Flask app factory & blueprint registration
│   ├── config.py                 # Environment-driven configuration
│   ├── extensions.py             # DB, JWT, CORS extensions
│   ├── models/                   # 12 SQLAlchemy model modules (16 DB tables)
│   ├── routes/                   # 12 REST API blueprints
│   ├── services/                 # Access control & GitHub API client
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment template (no secrets)
│   └── run.py                    # Development server entry point
├── database/                     # Schema SQL & data dictionary
├── dataset/                      # Authoritative Apache defect dataset
├── docs/                         # API, User, Deployment, and Testing docs
├── frontend/                     # React + Vite SPA
├── postman/                      # Postman API collection
├── scripts/                      # DB setup, migrations & verification suites
├── tests/                        # Pytest automated API test suite
├── LICENSE                       # MIT License
├── start_bugflow.bat             # One-click Windows startup script
└── stop_bugflow.bat              # Shutdown script
```

---

## 5. User Roles & Permissions

1. **Admin (`ADMIN`):** Full system oversight across all 8 projects and 735 issues, user creation/role management/activation, sprint oversight, GitHub repository token configuration, and full executive analytics.
2. **Project Manager (`PROJECT_MANAGER`):** Manages assigned projects, creates and controls sprints, assigns developers to issues, and monitors project quality health.
3. **Developer (`DEVELOPER`):** Views assigned issues and sprints, transitions defects (`Open` → `In Progress` → `Testing` / `Resolved`), posts technical comments, and links commits.
4. **Tester (`TESTER`):** Reports new bugs, verifies fixes in the `Testing` queue (`Testing` → `Resolved` → `Closed`), and reopens failed fixes (automatically incrementing `reopen_count`).

---

## 6. Core Workflows

### Issue Lifecycle
`Open` → `In Progress` → `Testing` → `Resolved` → `Closed`  
*(Testers and PMs can also reopen issues from `Testing`, `Resolved`, or `Closed` back to `Open` or `In Progress`, recorded in `issue_status_history`.)*

### Sprint Management
- Projects organize work into **Planned**, **Active**, and **Completed** sprints.
- Unassigned project issues live in the **Backlog** (`/api/sprints/<sprint_id>/backlog`) and can be moved into or out of sprints.

### Analytics & Reporting
- **Reports (`/reports`):** Executive summary of total/resolved/unresolved issues, resolution rate, average resolution hours, severity/priority breakdowns, and PDF export.
- **Analytics (`/analytics`):** Multi-project overview, issue age brackets (`< 7d`, `7-30d`, `30-60d`, `> 60d`), and component/module hotspots.

### GitHub & CI/CD Integration
- Live repository connection status, branch listing, commit feed, and unified diff modal.
- Automatic issue linking via `BUG-XXXXX` commit messages or manual linking.
- GitHub Actions workflow runs and an integrated `pytest` runner (`POST /api/cicd/run-tests`).

---

## 7. Installation & Setup

### Prerequisites
- Python 3.12+
- Node.js 20+ & npm
- PostgreSQL 17

### 1. Environment Configuration
Copy the example environment file and configure your local values (never commit `.env`):
```powershell
Copy-Item backend\.env.example backend\.env
```
Edit `backend/.env` with your PostgreSQL credentials, Flask/JWT secret keys, and optional `GITHUB_TOKEN` (with `repo` and `workflow` scopes).

### 2. Database Configuration
Create the PostgreSQL database `bugflow_db`, then verify connectivity and initialize tables:
```powershell
python scripts/test_db_connection.py
```

### 3. Install Dependencies
**Backend:**
```powershell
pip install -r backend/requirements.txt
```
**Frontend:**
```powershell
cd frontend
npm install
cd ..
```

---

## 8. Running the Application

### Option A: Quick Start (Windows)
```powershell
.\start_bugflow.bat
```

### Option B: Manual Startup
**Terminal 1 – Backend (Port 5000):**
```powershell
python backend/run.py
```
**Terminal 2 – Frontend (Port 5173):**
```powershell
cd frontend
npm run dev -- --host
```
Open `http://localhost:5173` in your browser. See `DEMO_CREDENTIALS.md` for role test accounts.

---

## 9. Testing Instructions

Make sure the Flask server is running on port 5000 before running live API suites:

```powershell
# 1. Core Pytest Backend Suite (14 tests)
pytest tests/ -v

# 2. Full End-to-End Integration Suite (29 checks)
python scripts/test_milestone4_integration.py

# 3. Security & RBAC Audit Suite (18 checks)
python scripts/test_security_audit.py

# 4. API Performance Benchmark
python scripts/benchmark_performance.py

# 5. Frontend Production Build Check
cd frontend; npm run build
```

---

## 10. Documentation & License

- [API Documentation](docs/API_DOCUMENTATION.md)
- [User Guide](docs/USER_GUIDE.md)
- [Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [Testing Report](docs/TESTING_REPORT.md)
- [Data Dictionary](database/README_data_dictionary.md)
- [Demo Credentials](DEMO_CREDENTIALS.md)
- [MIT License](LICENSE) — Copyright (c) 2026 Krupa B T

---

## 11. Connect

- **Email Me:** [krupabt83@gmail.com](mailto:krupabt83@gmail.com)
- **GitHub:** [https://github.com/krupabt/BugFlow](https://github.com/krupabt/BugFlow)
