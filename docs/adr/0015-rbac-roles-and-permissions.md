# ADR-0015: Separate Roles from Users with Database-Backed Permissions

## Status

Accepted — 2026-11-30

## Context

ADR-0014 guarded the admin console with a single boolean-ish column,
`users.role in {user, admin, publisher}`. That cannot express the product's real
responsibilities: catalog editors must not touch accounts, support staff need
read access to users and orders, and a new colleague may take over part of an
existing administrator's duties. The homework also requires a role/permission
matrix, a documented database design and server-side enforcement.

## Options Considered

1. **Keep the single `users.role` column and add more enum values.** Simple, but
   every new combination needs a code change, one person cannot hold two roles,
   and the matrix would have to be hardcoded in both backend and frontend.
2. **Store permissions directly on the user.** Flexible but unmanageable: no
   reusable bundles, no way to revoke a responsibility consistently.
3. **Roles + permissions with join tables (RBAC).** `roles`,
   `permissions`, `role_permissions`, `user_roles`, with the permission catalog
   defined in code and mirrored into the database. More tables, but the matrix
   is data, assignments are transferable, and authorization is one indexed join.

## Decision

We chose Option 3. Authorization is resolved per request from `user_roles →
role_permissions → permissions`; each admin route declares
`require_permission("…")`. `users.role` is kept only as a mirrored display
column for backwards compatibility and is rewritten whenever the role set
changes. `super_admin` keeps an immutable permission set, and the system refuses
to remove the last active super administrator. Every sensitive change appends to
`audit_logs`.

## Consequences

- Positive: new responsibilities are a data change, not a deployment; one user
  can hold several roles; server-side enforcement is testable per permission.
- Positive: the audit trail makes role changes reviewable.
- Negative: two more join tables and a permission catalog to keep coherent; the
  legacy column must stay in sync.
- Neutral: permission checks are read-only joins, so caching can be added later
  without changing call sites.

## References

- `docs/role-permission-matrix.md`, `DATABASE-DESIGN.md`,
  `docs/dashboard-specification.md`
- `specs/FEAT-027-rbac-dashboards/{SPEC,PLAN}.md`
- ADR-0014 (admin role authorization), superseded in scope by this ADR for the
  admin console guard.
