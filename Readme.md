# SQLPrep

SQLPrep (SQLForge) is a full-stack SQL learning and practice platform. It combines structured curriculum lessons with an interactive SQL workspace where users can run queries against synthetic databases, submit solutions, and track progress.

## Features

- **Curriculum roadmap** – SQL topics organized into levels with lessons and practice questions.
- **Interactive SQL workspace** – Write and run SQL queries in a browser-based editor.
- **Query execution & evaluation** – FastAPI backend executes queries in isolated SQLite environments and checks submissions against test cases.
- **Progress tracking** – Tracks solved questions, XP, streaks, badges, and recommendations.
- **Synthetic practice databases** – Built-in sample databases (company, ecommerce, university, banking) for exercises.

## Tech Stack

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Monaco Editor
- **Backend:** FastAPI, Pydantic, SQLAlchemy, SQLite, sqlglot
- **Testing:** pytest

## Project Structure

```text
Sql-Prep/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/             # API routes
│   │   ├── curriculum/      # Curriculum/lesson definitions
│   │   ├── data/            # Synthetic database seed data
│   │   ├── db/              # SQLAlchemy models and session setup
│   │   ├── engine/          # SQL execution, AST guard, evaluation
│   │   ├── question_bank/   # Practice questions
│   │   ├── repositories/    # Data access/repository layer
│   │   └── services/        # Business logic (progress, etc.)
│   └── tests/               # Backend tests
├── frontend/                # React + Vite frontend
│   └── src/
│       ├── components/      # UI components
│       ├── pages/           # App pages/routes
│       ├── services/        # API and frontend services
│       └── types/           # TypeScript types
├── package.json             # Root convenience scripts
└── Readme.md
```

## Prerequisites

- **Node.js** (LTS recommended) and **npm**
- **Python 3.12+**
- **Docker Desktop** (for PostgreSQL)

## Getting Started

### 1. Clone and open the project

```bash
git clone https://github.com/velumani18/Sql-Prep
cd Sql-Prep
```

### 2. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Key variables:
- `DATABASE_URL` - PostgreSQL connection for auth/progress/user data
- `JWT_SECRET_KEY` - JWT signing secret (change in real use)
- `VITE_API_BASE_URL` - frontend API base URL

### 3. Start PostgreSQL (Docker)

```powershell
docker compose up -d
```

### 4. Run the backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH='.'
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend:
- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

> **Storage split:** PostgreSQL stores user auth/progress data. SQL practice execution still uses isolated in-memory SQLite sandboxes.

### 5. Run the frontend (React + Vite)

Open a new terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173` (default Vite).

## Authentication

- Signup: `/signup`
- Login: `/login`
- Auth API: `/api/auth/signup`, `/api/auth/login`, `/api/auth/me`, `/api/auth/logout`
- Passwords are hashed and JWT bearer tokens are used for authenticated endpoints.

## Root Scripts

The root `package.json` includes convenience scripts:

```bash
npm run dev            # Runs frontend dev server
npm run dev:frontend   # Runs frontend dev server
npm run build          # Builds frontend
npm run backend        # Runs backend using backend\.venv (Windows/PowerShell)
npm run test           # Runs backend pytest using backend\.venv (Windows/PowerShell)
```

> If you use `backend/.venv` or a different environment layout, adjust the root scripts or use the manual commands above.

## Running Tests

From the project root (with backend dependencies installed):

```powershell
$env:PYTHONPATH='backend'
pytest backend/tests
```

Or use the root script if your environment matches it:

```bash
npm run test
```

## Notes

- The frontend API client is configured to call the backend at `http://localhost:8000/api`.
- Start the backend before using workspace execution/submission features.
- Synthetic databases and question content are seeded from the backend application code.
