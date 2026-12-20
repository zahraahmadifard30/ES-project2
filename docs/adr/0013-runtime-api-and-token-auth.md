# ADR-0013: Serve the catalog from a runtime API with bearer tokens

## Status
Accepted

## Context
Every frontend screen was built on bundled mock modules (`data/books.ts`, `data/account.ts`)
while the backend exposed only `/health/live`. Before the milestone hand-over the account,
catalog, wallet and reading flows had to become real, without a week of infrastructure work
or a rewrite of the existing views. Three choices had to be made together: how the client
authenticates, how passwords are hashed, and what the public pages show when the API is not
running.

## Options Considered
1. **Session cookies + server-rendered guard** — simplest revocation, but it needs CSRF
   handling, a same-site deployment story and a router rewrite; the Vite dev server and the
   API already run on different ports.
2. **Bearer JWT in `Authorization` + token in `localStorage`** — no CSRF surface, works
   across ports, trivial for the typed client to attach; revocation needs a token lifetime
   short enough to be acceptable, and XSS becomes the main risk.
3. **Keep mocks and document the gap** — zero risk today, but the delivered product cannot
   register, log in, buy or read.

Hashing: `passlib[argon2]` was already listed, but passlib is unmaintained and imports the
`crypt` module that Python 3.13 removed; the project runs Python 3.14. `argon2-cffi` is the
maintained library passlib wrapped.

Availability: the public catalog (home, search, detail) must never render empty during a
demo if the API process is not started.

## Decision
We chose **Option 2** with `argon2-cffi` and a **catalog-only offline fallback**:
- `POST /api/v1/auth/*` returns `{accessToken, tokenType, user}`; the client stores the token
  in `localStorage` and sends `Authorization: Bearer …` through one `apiRequest` helper.
- Every `/api/v1/me/*` route derives the user from the token and scopes rows by `user.id`.
- `src/api/catalog.ts` catches transport failures and answers from the bundled catalog;
  authenticated flows (`/dashboard`, `/read/:id`, purchase, favorites) never fall back and
  surface the API error instead.
- `passlib` is replaced by `argon2-cffi` in `pyproject.toml`.

## Consequences
- Positive: the runtime is real (SQLite + SQLAlchemy 2.0 async) with 46 backend tests, and
  the public pages stay demo-able without a backend.
- Positive: one HTTP boundary (`src/api/client.ts`) keeps auth headers, Persian error
  messages and the base URL in a single place.
- Negative: `localStorage` tokens are readable by any script on the page; a production
  revision should use an HttpOnly refresh cookie and a short access token.
- Negative: the catalog fallback can hide a broken API during demos; the API status is
  therefore documented in the README and `/health/ready`.
- Neutral: no refresh-token rotation yet; the access token lives 120 minutes.

## References
- ADR-0011 (Vue toolchain), ADR-0012 (text-only catalog)
- `specs/FEAT-001-auth/PLAN.md`, `specs/FEAT-025-api-client/PLAN.md`
- `backend/app/core/security.py`, `frontend/src/api/client.ts`
