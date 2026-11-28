# AGENTS.md

Guidance for coding agents working in this repository.

## Project Overview

SQLPrep / SQLForge is a full-stack SQL learning and practice platform:
- **Frontend**: React + TypeScript + Vite + Tailwind + Monaco editor.
- **Backend**: FastAPI app providing curriculum, question bank, SQL execution/evaluation, auth, and progress APIs.
- **Core value**: users learn SQL topics, run queries in a workspace, submit solutions against test cases, and track progress.

## Repository Layout

```text
Sql-Prep/
├── backend/
│   ├── app/
│   │   ├── api/             # FastAPI routers (auth, curriculum, questions, databases, sql, progress)
│   │   ├── curriculum/      # Curriculum/lesson content
│   │   ├── data/            # Synthetic SQL practice database seeds
│   │   ├── db/              # SQLAlchemy models/session for app persistence
│   │   ├── engine/          # SQL execution, AST guard, evaluator, DB manager
│   │   ├── models/          # Pydantic request/response models
│   │   ├── question_bank/   # Practice questions by topic
│   │   ├── repositories/    # Repository access layer
│   │   └── services/        # Business logic (progress, etc.)
│   └── tests/
├── frontend/
│   └── src/
│       ├── components/      # UI/workspace/common components
│       ├── pages/           # Route pages
│       ├── services/        # API clients and frontend service wrappers
│       └── types/           # TypeScript types
├── package.json             # Root convenience scripts (Windows/PowerShell oriented)
└── Readme.md
```

## Run Commands

Run commands from repo root unless noted.

### Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi uvicorn sqlalchemy pydantic sqlglot pytest
$env:PYTHONPATH='.'
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

### Frontend (Vite)

```powershell
cd frontend
npm install
npm run dev
```

Frontend expects backend at `http://localhost:8000/api` (`frontend/src/services/apiClient.ts`).

### Tests

```powershell
$env:PYTHONPATH='backend'
pytest backend/tests
```

Root scripts exist in `package.json`, but they assume `backend\.venv` and PowerShell.

## Data & Storage Responsibilities

### Current state

- **SQL practice execution**: uses synthetic in-memory SQLite databases created per execution/evaluation from seed DDL/DML (`backend/app/engine/*`, `backend/app/data/*`). This is for running user-submitted SQL safely.
- **App/progress persistence**: currently uses SQLAlchemy with SQLite by default (`sqlforge_progress.db`) and optional PostgreSQL via `DATABASE_URL` (`backend/app/db/session.py`). Stores demo user, submissions, topic/question progress, badges, streak fields.
- **Auth**: currently demo/fake auth. Login/signup accept credentials without real verification, return hardcoded demo token, and use `usr-demo` (`backend/app/api/auth.py`, `frontend/src/services/authService.ts`).

### Active architecture direction

When implementing user/auth/progress work, prefer this split:

- **MongoDB**: user authentication/accounts and user-specific learning data, such as profile, questions attended/attempted/solved, submission history metadata, streak maintenance, XP/badges/progress as applicable.
- **SQLite/PostgreSQL**: SQL practice database engine/sandbox and relational dataset execution only. Do **not** treat practice SQL databases as the primary store for user account identity.

If changing storage, keep API contracts stable where possible or update frontend services/types together.

## Important Implementation Notes

- **Frontend has mock fallbacks**: many services fall back to `frontend/src/services/mockData.ts` when backend calls fail. This can hide integration bugs; verify real API responses before assuming a feature works.
- **Question lookup**: backend question endpoints resolve by ID or slug through question bank registry/repo. Missing slugs return 404.
- **Execution modes**: backend expects `ExecutionMode` values `read_only` or `ddl_dml` (see `backend/app/engine/types.py`). Frontend should send lowercase enum values.
- **Progress is demo-user centric today**: `progress_service` defaults to `usr-demo`; changing auth requires threading real user identity through progress/submission APIs.
- **Synthetic DBs are seeded in code**: question bank and curriculum are Python modules, not external CMS content.

## Agent Working Guidelines

- Read relevant files before editing; prefer small, targeted changes.
- Do not remove mock fallback behavior unless replacing it with a deliberate, tested UX/error strategy.
- When adding auth, implement secure password handling, real sessions/tokens, and user identity propagation; do not keep hardcoded demo tokens.
- When adding MongoDB user tracking, define clear schemas/indexes for users, question attempts, solved status, and streak calculations.
- Keep frontend and backend types in sync (`frontend/src/types`, `frontend/src/services/*`, `backend/app/models`, API response shapes).
- For Windows local dev, prefer PowerShell commands shown above.


## Subagent Collaboration

When a task is complex enough to benefit from parallel execution, use specialized subagents where supported.

### Suggested Responsibilities

- **Backend Agent:** FastAPI, APIs, services, repositories and business logic.
- **Frontend Agent:** React, TypeScript, UI components and API integration.
- **Database Agent:** PostgreSQL, MongoDB, schemas, migrations and persistence.
- **Testing Agent:** Pytest, Vitest, integration tests and regression testing.

### Main Agent Responsibilities

1. Understand the complete task and inspect the relevant code.
2. Break the task into independent subtasks.
3. Delegate suitable subtasks to specialized subagents.
4. Run independent tasks in parallel whenever possible.
5. Coordinate shared API contracts and dependencies.
6. Review all subagent changes.
7. Resolve integration issues and merge implementations.
8. Run relevant tests before declaring completion.
9. Provide a summary of changes, test results and remaining issues.

### Collaboration Guidelines

- Avoid multiple agents modifying the same files simultaneously.
- Assign clear file ownership before delegation.
- Share API contracts before parallel frontend/backend implementation.
- Database changes must be communicated to the backend agent.
- Frontend changes must remain consistent with backend API contracts.
- Testing should cover the integrated implementation, not just individual components.
- Do not delegate trivial tasks unnecessarily.
- Do not introduce unnecessary abstractions or over-engineer solutions.
- Preserve existing functionality unless the task explicitly requires changes.
- Never assume a subagent's work is correct without reviewing it.
- If parallel execution is not supported, complete tasks sequentially.

### Completion Requirements

Before reporting a task as complete:

- Review all modified files.
- Verify frontend and backend compatibility.
- Run relevant automated tests.
- Check for regressions.
- Report completed work, tests performed and any outstanding issues.
