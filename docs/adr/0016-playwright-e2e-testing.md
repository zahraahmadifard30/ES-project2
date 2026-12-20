# ADR-0016: Use Playwright for Browser End-to-End Tests

## Status

Accepted — 2026-12-20

## Context

The homework requires real browser tests of the main flows (login, RBAC
menus, role assignment, CRUD) and the test plan (`docs/test-plan.md` §۳.۸)
already lists the scenarios, but Vitest runs in jsdom and cannot exercise the
Vue app against the real FastAPI + SQLite stack. Adding a browser test tool is
a new development dependency and a cross-cutting convention, so it needs an
ADR under AGENTS.md §4.2.

Constraints: the project has no containers (ADR-0003), the host is Windows with
`py` as the only Python launcher, and the public Playwright browser CDN is not
reachable from some networks (it answered `403 Access denied` during the first
install attempt).

## Options Considered

1. **Cypress** — good DX, but its default binary download has the same
   regional access problem and it runs inside an iframe model that is a poor
   fit for verifying direct API `403`s.
2. **Playwright Test (`@playwright/test`)** — first-class multi-context,
   built-in `request` fixture for API-level RBAC checks, and can launch the
   locally installed Chrome/Edge through `channel` instead of downloading a
   browser. One dev dependency, no runtime dependency.
3. **Manual browser checklist only** — no repeatability, no evidence in CI.

## Decision

We chose Option 2. Playwright Test is a **devDependency of `frontend`** and
lives in `frontend/e2e/`. `playwright.config.ts` starts two throwaway servers
itself:

- the FastAPI backend on port **8001** with a separate SQLite file
  (`backend/e2e.db`, deleted before every run) and CORS for port 5175;
- the Vite dev server on port **5175** with `VITE_API_URL` pointing at 8001.

So `dev.db` and the normal dev servers (8000 / 5174) are never touched. The
browser is the system-installed Chrome by default (`channel: 'chrome'`);
`E2E_CHANNEL=msedge` or `E2E_BROWSER=chromium` switches it when a downloaded
Chromium is available. Tests run with **one worker** because they share the
seeded database in a fixed order and clean up the state they change.

## Consequences

- Positive: real browser + real API + real SQLite; direct `403` checks on the
  API use the `request` fixture; no extra service to run for developers.
- Positive: no production dependency, no container, no change to the schema.
- Negative: one more devDependency and test folder; the system browser must be
  installed (Edge ships with Windows, Chrome is common).
- Negative: tests are not parallel by design, so the suite takes longer than
  unit tests.
- Neutral: `frontend/e2e-report/` and `frontend/test-results/` are ignored by
  git.

## References

- `docs/test-plan.md` §۳.۸, §۴
- `frontend/playwright.config.ts`, `frontend/e2e/`
- AGENTS.md §4.2 (ADR discipline), §5 (dependencies need an ADR)
