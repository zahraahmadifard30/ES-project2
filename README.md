# ES-project — Digital Library Platform

A professional digital library management platform (Vue 3 + FastAPI + SQLite/PostgreSQL).

Stack: Vue.js 3 (Composition API) + Vue Router + Pinia + Vitest · FastAPI +
SQLAlchemy 2.0 async + Pydantic v2 + pytest
Methodology: TDD + Spec-Driven Development

## Quick start

### 1. API (port 8000)

```bash
cd backend

# First time: create and activate a virtual environment
py -m venv .venv
.venv\Scripts\Activate.ps1             # PowerShell
# source .venv/Scripts/activate        # Git Bash

# First time: install dependencies
py -m pip install -r requirements.txt

# Load demo data (optional: the app also seeds on first start)
py seed.py

# Run the API
py start_server.py --reload
```

`start_server.py` runs on `127.0.0.1:8000` and works from any folder
(`--host`, `--port`, `--reload`). `requirements.txt` mirrors the dependency list in
`pyproject.toml`; you can also install the package with `pip install -e ".[dev]"`.

- Readiness: <http://127.0.0.1:8000/health/ready>
- Interactive docs: <http://127.0.0.1:8000/docs>
- The database (`backend/dev.db`, SQLite) is created and seeded on first start.
- Demo account: `sara@example.com` / `password123` (wallet 320,000 Toman, three books,
  three favorites).
- Demo admin: `admin@example.com` / `admin12345` — the admin console is at
  <http://127.0.0.1:5174/admin> (FEAT-006 + FEAT-012).

### 2. Frontend (port 5174)

```bash
cd frontend
npm install                            # first time only
npm run dev                            # http://127.0.0.1:5174
```

The client reads the API base URL from `VITE_API_URL` (default `http://127.0.0.1:8000`).
If the API is not running, the home/search/detail pages still render the bundled catalog;
sign-in, the dashboard, purchases and the reader need the API.

## Checks

| What | Command |
|------|---------|
| Backend tests | `cd backend && py -m pytest -q` (77 tests) |
| Frontend tests | `cd frontend && npm test` (113 tests) |
| Typecheck | `cd frontend && npm run typecheck` |
| Build | `cd frontend && npm run build` |

## Pages

`/` home · `/search` catalog search · `/books/:id` detail · `/read/:id` reader ·
`/dashboard` account panel · `/login`, `/register` · `/about`, `/contact`

## Documentation

- `srs.md` — Persian software requirements (authoritative product scope)
- `AGENTS.md` — governance rules and canonical structure
- `Task-List.md` — feature gate checklist
- `docs/REQUIREMENTS-TRACE.md` — requirement to feature map
- `docs/architecture/SAD.md` — software architecture document
- `docs/adr/` — architecture decision records (ADR-0013 covers the API session model)

Last updated: 2026-11-28
