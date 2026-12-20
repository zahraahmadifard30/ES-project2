# PLAN.md — FEAT-001: Authentication & Registration

## Backend Design

- **Model** `User` (`app/models.py`): `id`, `email` (unique, lowercase), `full_name`,
  `password_hash`, `role` (`user`), `is_active`, `created_at` (UTC). A one-to-one
  `Wallet` row is created with every account.
- **Hashing** `app/core/security.py`: `argon2-cffi` `PasswordHasher` (argon2id) instead of
  passlib, which is unmaintained and imports the removed `crypt` module on Python 3.13+
  (ADR-0013).
- **Tokens**: HS256 JWT with `sub`, `iat`, `exp`. Lifetime
  `ACCESS_TOKEN_EXPIRE_MINUTES` (120 minutes for the demo). `decode_access_token`
  returns `int | None`, so every invalid token collapses to "no session".
- **Endpoints** (`app/api/routes/auth.py`):
  - `POST /api/v1/auth/register` → 201 `{accessToken, tokenType, user}`; 409 on a
    duplicate email; 422 on a malformed email or a password shorter than 8 characters.
  - `POST /api/v1/auth/login` → 200 with the same envelope; 401 for a wrong
    email/password pair (identical message for both cases); 403 for an inactive account.
  - `GET /api/v1/auth/me` → 200 for a valid bearer token, 401 otherwise.
- **Dependency** `app/api/deps.py`: `get_optional_user` (never raises) and
  `get_current_user` (401 with `WWW-Authenticate: Bearer`). Public catalog routes use the
  optional variant to mark owned/favorite books; `/me/*` uses the strict one.
- **Serialization**: Pydantic models in `app/schemas.py` use a camel-case alias
  generator, so the Vue client consumes responses without a mapping layer.

## Frontend Design

- `src/api/auth.ts` wraps the three endpoints; `src/stores/auth.ts` owns
  `user`, `token`, `isLoading`, `error`, `isAuthenticated`.
- The access token is persisted in `localStorage` (`library.accessToken`) through
  `src/api/client.ts`; `restore()` re-hydrates the session from `/auth/me` at boot
  (`src/main.ts`).
- `router.beforeEach` sends guests away from `/dashboard` and `/read/:id` to
  `/login?redirect=…`; the login form honours `redirect`.
- `AppHeader` swaps the «ورود» link for the account name plus «خروج» when signed in.

## Test Plan (TDD)

- `backend/tests/test_auth.py` (8): register envelope, duplicate email, short password,
  demo login, wrong password, `/me` without a token, `/me` with a token, garbage token.
- `frontend/tests/unit/LoginView.spec.ts` (7): validation, success, `redirect`, server error.
- `frontend/tests/unit/RegisterView.spec.ts` (3): field set, password rules, success path.
- `frontend/tests/unit/AppHeader.spec.ts` (5): guest and signed-in header states.

## Migration Notes

`create_schema()` runs `Base.metadata.create_all` at startup for development. Alembic is
installed but has no baseline revision yet; generating the initial migration is part of
the PostgreSQL cut-over and must not be forgotten before production.

## Risks & Mitigations

- **No refresh token yet.** The access token lives 120 minutes; a later revision adds a
  refresh endpoint plus server-side revocation (SPEC revision 2 lists it as deferred).
- **Token in localStorage.** Acceptable for a coursework demo; production should move the
  refresh token to an HttpOnly cookie and keep the access token in memory.
- **`SECRET_KEY` default.** `.env.example` ships `change-me-in-production`; deployments
  must override it.
- **Rate limiting.** Not implemented (no `slowapi`); login brute force is only slowed by
  argon2's cost.

Last updated: 2026-11-28
