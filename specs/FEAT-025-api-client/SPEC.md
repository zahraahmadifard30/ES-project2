# SPEC.md — FEAT-025: Runtime API Client & Token Session

## User Story

As the frontend codebase,
I want one typed HTTP client and one session store,
so that every screen talks to the API the same way, with consistent errors and auth.

## Acceptance Criteria

1. AC-1: `src/api/client.ts` is the only module that calls `fetch`; it prepends
   `VITE_API_URL` (default `http://127.0.0.1:8000`) and attaches the bearer token.
2. AC-2: Network failures and non-2xx responses become an `ApiError` with a Persian
   message (`detail` from the API when present) and the HTTP status (0 for transport).
3. AC-3: The access token is stored under `library.accessToken` and removed on logout;
   storage errors never break the session.
4. AC-4: `useAuthStore` exposes `user`, `token`, `isLoading`, `error`, `isAuthenticated`,
   `login`, `register`, `logout` and `restore`.
5. AC-5: `restore()` runs once at boot, refreshes the user from `/auth/me` and clears a
   stale token instead of leaving a half session.
6. AC-6: Public views (home, search, detail) fall back to `data/books.ts` when the API is
   unreachable; private views never invent data and show the error instead.
7. AC-7: 204 responses resolve without parsing a body; JSON parse failures do not throw a
   raw `SyntaxError`.

## Out of Scope

- Refresh-token rotation and request retry/backoff (Revision 3 with FEAT-001).
- Generated types from the OpenAPI schema; the interfaces are hand-written for now.
- Offline caching of private data (service worker).

## Non-Functional Requirements

- No production dependency is added; the client uses the platform `fetch`.
- Every request is abortable-free but short-lived; no request is fired during SSR (SPA).
- Errors are Persian and user-facing, never raw stack traces.

## Open Questions

- Generate TypeScript types from `/openapi.json` once the API surface stabilises? Tracked
  with FEAT-006 admin CRUD.

Last updated: 2026-11-28
