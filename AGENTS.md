# AGENTS.md — Digital Library Platform

> This file governs how AI coding agents and human developers interact with this repository.
> Every architectural decision must be traceable. Every feature must be specced before it is built.

---

## 1. Project Identity

What we are building: A professional digital library management platform
(similar to Ketabrah.com) where users can browse, search, read, and manage
digital books.

Technology Stack (non-negotiable unless an ADR supersedes it):

- Frontend: Vue.js 3 (Composition API, script setup), Vue Router, Pinia, Vitest
- Frontend tooling: Vite, TypeScript strict, vue-tsc, @testing-library/vue,
  jsdom; Vazirmatn bundled from npm (ADR-0011). Dev server on
  http://127.0.0.1:5174.
- Backend: FastAPI (Python 3.11+), SQLAlchemy 2.0 (async), Pydantic v2, pytest
- Database: PostgreSQL (production), SQLite (test and development only)
- Development Methodology: Test-Driven Development (TDD) — Red → Green → Refactor
- Documentation Discipline: Spec-Driven Development (SDD) with mandatory
  SPEC.md and PLAN.md per feature; ADR for every architectural decision

UI design reference (read-only): `D:\auction-shop-dev` (React 19 + Tailwind 4).
Behaviour is ported to Vue 3; its code and files are never edited or copied.

Source requirements: `srs.md` (Persian SRS, آذر ۱۴۰۵) is the authoritative
product scope. `docs/REQUIREMENTS-TRACE.md` maps its requirement IDs to the
FEAT- IDs used by `Task-List.md`, SPECs and ADRs.

Catalog scope: text books only. Audiobooks are out of scope for this milestone
and `Book` has no kind field (ADR-0012).

---

## 2. Directory Structure (canonical)

D:\ES-project\
├── AGENTS.md
├── Task-List.md
├── README.md
├── .gitignore
├── docs\
│   ├── REQUIREMENTS-TRACE.md
│   ├── architecture\
│   │   ├── README.md
│   │   └── SAD.md
│   └── adr\
│       ├── README.md
│       ├── 0001-use-vue-fastapi-tdd.md
│       ├── 0002-database-portability.md
│       ├── 0003-no-container-deployment.md
│       ├── 0004-no-redis-in-v1.md
│       ├── 0010-book-types-and-wallet.md
│       ├── 0011-vue-frontend-toolchain.md
│       ├── 0012-text-only-catalog.md
│       └── 0013-runtime-api-and-token-auth.md
├── specs\
│   └── README.md
├── backend\
│   ├── pyproject.toml
│   ├── .env.example
│   ├── app\
│   │   ├── __init__.py
│   │   ├── main.py          (lifespan: schema + seed, CORS, routers)
│   │   ├── models.py        (User, Book, Wallet, LibraryItem, Favorite, Order)
│   │   ├── schemas.py       (camel-case Pydantic contracts)
│   │   ├── api\{deps.py, routes\{auth,books,me}.py}
│   │   ├── core\{config,database,security}.py
│   │   ├── db\seed.py       (demo catalog + demo account)
│   │   └── services\search.py (Persian normalization)
│   └── tests\
│       ├── __init__.py
│       ├── conftest.py      (throwaway SQLite + seeded fixtures)
│       ├── test_health.py
│       ├── test_auth.py
│       ├── test_books.py
│       ├── test_library.py
│       ├── test_wallet_purchase.py
│       └── unit\test_search.py
└── frontend\
    ├── package.json
    ├── index.html
    ├── tsconfig.json
    ├── vite.config.ts
    ├── vitest.config.ts
    ├── src\
    │   ├── main.ts
    │   ├── App.vue
    │   ├── assets\{main,pages}.css + hero-library.jpg
    │   ├── components\
    │   │   ├── book\{BookCard,BookCover,BookDetailContent,BookSection}.vue
    │   │   ├── layout\{AppHeader,AppFooter,AuthShell}.vue
    │   │   ├── search\SearchBox.vue
    │   │   └── ui\{FormField,ThemeToggle}.vue
    │   ├── composables\useTheme.ts
    │   ├── api\{account,auth,catalog,client}.ts
│   ├── data\{books,reviews}.ts
    │   ├── router\index.ts
    │   ├── stores\auth.ts
    │   ├── utils\{format,search,validation}.ts
    │   └── views\
    │       ├── HomeView.vue
    │       ├── SearchView.vue
    │       ├── BookDetailView.vue
    │       ├── DashboardView.vue
    │       ├── AboutView.vue
    │       ├── ContactView.vue
    │       ├── LoginView.vue
    │       ├── RegisterView.vue
    │       └── ReaderView.vue
    └── tests\unit\
        ├── setup.ts
        ├── AboutView.spec.ts
        ├── AppHeader.spec.ts
        ├── BookCard.spec.ts
        ├── BookCover.spec.ts
        ├── BookDetailView.spec.ts
        ├── ContactView.spec.ts
        ├── DashboardView.spec.ts
        ├── FormField.spec.ts
        ├── HomeView.spec.ts
        ├── LoginView.spec.ts
    ├── ReaderView.spec.ts
    ├── RegisterView.spec.ts
        ├── SearchBox.spec.ts
        ├── SearchView.spec.ts
        ├── ThemeToggle.spec.ts
        ├── format.spec.ts
        ├── search.spec.ts
        └── useTheme.spec.ts

---

## 3. Mandatory Workflow for Every New Feature

No feature code may be written before the following gates pass, in order:

### Gate 1 — Task-List.md entry
Add a row to Task-List.md with: Feature ID, name, linked SPEC.md and PLAN.md
paths, Status Planning.

### Gate 2 — SPEC.md
Create specs/{feature-id}-{feature-slug}/SPEC.md. Answers WHAT and WHY,
never HOW. Required sections: User Story, Acceptance Criteria, Out of Scope,
Non-Functional Requirements, Open Questions.

### Gate 3 — PLAN.md
Create specs/{feature-id}-{feature-slug}/PLAN.md. Answers HOW.
Required sections: Backend Design, Frontend Design, Test Plan (TDD),
Migration Notes, Risks & Mitigations.

### Gate 4 — ADR (if architectural decision made)
New pattern, technology, or cross-cutting concern → ADR in docs/adr/.

### Gate 5 — Implementation (TDD)
1. Write failing tests (Red).
2. Minimal implementation to pass (Green).
3. Refactor.
4. Update Task-List.md status to Done.

---

## 4. Agent Behavioral Rules

### 4.1 Test-First Enforcement
- Every new API endpoint must have a test before implementation.
- Every new component or composable must have a Vitest test before implementation.
- Never write implementation code without a failing test.

### 4.2 ADR Discipline
Write an ADR when: choosing between viable approaches; introducing a
dependency; changing a documented decision; establishing a convention.
Do not write an ADR for: bug fixes; style; trivial decisions.
When superseding: mark old as Superseded by ADR-XXXX, never rewrite.

### 4.3 Frontend Testing Rules
- Use @testing-library/vue with render, not shallowMount.
- Prefer semantic queries (getByRole, getByText) over CSS selectors.
- Fresh createPinia() in beforeEach for store tests.
- Mock API calls at network or service boundary.

### 4.4 Backend Testing Rules
- Use pytest with TestClient or httpx.AsyncClient.
- tests/unit/ for pure logic; tests/integration/ for endpoints.
- Use fixtures in conftest.py.
- Test success and error paths.

### 4.5 Commit Messages
Conventional Commits: feat(...), test(...), docs(...), fix(...), chore(...).

### 4.6 Parallel Agent Work (OpenCode, DeepSeek, Buffy)

Several AI tools work on this repository. To stop their changes colliding:

1. **One agent, one branch.** Start on a `feature/FEAT-XXX-*` branch and check
   `git branch --show-current` plus `git status` before editing. Never start on
   a dirty tree.
2. **One feature, one file set.** An agent may only create or edit the files
   that belong to its own Task-List row: its `specs/FEAT-XXX-*/` folder, its
   backend modules/tests, its frontend views/components/tests. Never reformat,
   rename or delete another feature's files.
3. **Pull before starting:** `git fetch && git rebase origin/main` (or the
   shared integration branch). Resolve conflicts in your own hunk only.
4. **Commit only your own paths** (`git add <paths>`) with
   `feat(FEAT-XXX): ...` / `test(...)` / `docs(...)` messages. Do not amend or
   rebase commits written by another tool.
5. **Forbidden while others may have work in the tree:** `git push --force`,
   `git reset --hard`, `git checkout -- .`, committing directly to `main`.
6. **Shared files** (`AGENTS.md`, `Task-List.md`, `frontend/src/router/index.ts`,
   `frontend/src/main.ts`): the later feature rebases and re-applies its own
   hunk; it never overwrites the other feature's lines.
7. **The design reference `D:\auction-shop-dev` is read-only.** Never edit it
   and never copy its React/Tailwind code into `frontend/`; port behaviour only.
8. Before handing work over, report the branch, the files touched and the
   checks actually run so the next agent can rebase safely.

### 4.7 File Naming
- Python: snake_case modules, PascalCase classes.
- Vue: PascalCase.vue.
- Composables: useCamelCase.ts.
- Tests: *.test.ts (frontend), test_*.py (backend).

---

## 5. What Agents Must NEVER Do
- Never implement without Task-List entry, SPEC.md, PLAN.md.
- Never modify an accepted ADR (supersede it).
- Never write implementation before a failing test.
- Never add a production dependency without an ADR.
- Never commit directly to main.
- Never hardcode secrets.

---

## 6. ADR Template

# ADR-XXXX: Short Present-Tense Verb Phrase

## Status
Proposed | Accepted | Superseded by ADR-XXXX | Deprecated

## Context
What situation or problem prompted this decision?

## Options Considered
1. Option A — pros, cons.
2. Option B — pros, cons.

## Decision
We chose Option X because {reason}.

## Consequences
- Positive: ...
- Negative: ...
- Neutral: ...

## References
- Links.

---

## 7. Commands

| Task | Command |
|------|---------|
| Backend tests | cd D:\ES-project\backend && py -m pytest -v |
| Run backend | cd D:\ES-project\backend && py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 |
| API docs | http://127.0.0.1:8000/docs (readiness: /health/ready) |
| Demo account | sara@example.com / password123 (seeded with wallet and library) |
| Demo admin | admin@example.com / admin12345 — admin console at http://127.0.0.1:5174/admin |
| Run frontend | cd D:\ES-project\frontend && npm run dev   (http://127.0.0.1:5174) |
| Frontend tests | cd D:\ES-project\frontend && npm test |
| Frontend typecheck | cd D:\ES-project\frontend && npm run typecheck |
| Frontend build | cd D:\ES-project\frontend && npm run build |
| Lint backend | cd D:\ES-project\backend && ruff check . |

> Python on this host is only on the `py` launcher (`python` is the Microsoft Store
> alias). Dependencies: `py -m pip install -e ".[dev]"`.
> The frontend calls the API at `VITE_API_URL` (default `http://127.0.0.1:8000`);
> the public catalog falls back to bundled data when the API is offline (ADR-0013).

---

Last updated: 2026-11-28
