# PLAN.md — FEAT-025: Runtime API Client & Token Session

## Backend Design

No backend change: the client targets the existing `/api/v1` routes and relies on the
camel-case JSON contract from `backend/app/schemas.py` plus CORS for `127.0.0.1:5174`
(`CORS_ORIGINS` in `backend/app/core/config.py`).

## Frontend Design

- `src/api/client.ts`: `apiRequest<T>`, `queryString`, `ApiError`, `readStoredToken`,
  `writeStoredToken`, `API_BASE_URL`.
- Domain modules: `api/auth.ts`, `api/catalog.ts`, `api/account.ts` — pure functions over
  `apiRequest`, so views and tests depend on a narrow surface.
- `stores/auth.ts` holds the session and maps errors into `error` for the forms.
- `main.ts` awaits `restore()` before mounting, so a reload keeps the user signed in.
- `tests/unit/setup.ts` installs a rejecting `fetch` stub, which makes every unit test run
  offline and exercise the documented fallback instead of the live API.

## Test Plan (TDD)

- Login, register, header, dashboard and reader specs mock the `api/*` modules.
- The offline path is exercised by `HomeView`, `SearchView` and `BookDetailView` specs,
  which render the bundled catalog and never hit the network.

## Migration Notes

`data/account.ts` was deleted; `data/books.ts` stays as the public fallback and as the
fixture source for tests.

## Risks & Mitigations

- Silent fallback can mask a down API: authenticated screens fail loudly, and the README
  documents `/health/ready` plus the dev-server ports.
- Token in `localStorage` (see ADR-0013) — a later revision moves it to memory with an
  HttpOnly refresh cookie.

Last updated: 2026-11-28
