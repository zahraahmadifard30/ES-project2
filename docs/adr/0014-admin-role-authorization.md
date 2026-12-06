# ADR-0014: Authorize the admin console by server-verified user role

## Status
Accepted

## Context
FEAT-001 already stores a `role` on every user (`user` by default) and issues a
bearer access token that only carries the user id. FEAT-006 (book CRUD) and
FEAT-012 (user management) now need an admin-only area. The project has no
permission table, no admin session store and no policy engine, and adding one
would be a large detour for a single milestone with three roles.

Options considered:
1. **Role claim inside the JWT** — cheap, but a role change or a block only takes
   effect after the token expires (120 minutes), and a demoted admin keeps
   writing until then.
2. **Load the user from the token, then compare `user.role` in a FastAPI
   dependency** — one indexed primary-key read per request, changes apply on the
   next request, no new dependency.
3. **Permission tables / policy engine (Casbin, Oso)** — flexible, but another
   dependency, a migration and an ADR-heavy abstraction for three roles.

## Decision
We chose **Option 2**. `get_current_user` resolves the user from the token's
subject on every request, and `get_current_admin` returns 403 unless that freshly
loaded row has `role == "admin"` and the account is active. The Vue router guard
(`meta.requiresAdmin`) only improves the user experience; it is never the
security boundary. Self-demotion and self-block are refused so the console cannot
lock itself out.

## Consequences
- Positive: role and block changes take effect immediately; no new dependency;
  the same dependency protects future publisher routes (FEAT-007).
- Negative: one extra `SELECT` per authenticated request (already required for
  scoped `/me/*` routes, so no extra cost in practice).
- Neutral: the token format stays id-only, so logout/refresh work planned for
  FEAT-001 v2 does not need to revisit authorization.

## References
- `backend/app/api/deps.py`, `backend/app/api/routes/admin.py`
- `docs/adr/0013-runtime-api-and-token-auth.md`
- `docs/REQUIREMENTS-TRACE.md` §4 (REQ-ADM-01…07)
