# SPEC.md — FEAT-027: Role-Based Dashboards, Roles and Permissions

## User Story

As the library operator, I want users to hold one or more roles whose
permissions decide what they can see and do in the admin and reader panels, so
that a new colleague can take over part of someone's responsibilities by
assigning roles — without changing code — and nobody reaches an action their
role does not allow, even through the API.

## Acceptance Criteria

1. AC-1: The database stores roles, permissions, the role↔permission matrix,
   user↔role assignments and an audit trail as separate tables, and a user can
   hold several roles at once.
2. AC-2: `/api/v1/auth/me`, login and register responses include the account's
   `roles` and effective `permissions`; the Vue client builds its menus from
   them.
3. AC-3: Every admin endpoint requires a specific permission on the server;
   a member without that permission receives `403` with a Persian message even
   when the request bypasses the UI.
4. AC-4: The admin console exposes نمای کلی، کتابها، کاربران، نقشها و مجوزها and
   تاریخچهٔ فعالیت, and hides every section the signed-in account cannot use.
5. AC-5: An administrator with `roles.manage` can create a role, rename it,
   replace its permission set and delete an unused custom role.
6. AC-6: An administrator with `users.roles.manage` can replace a user's role
   set from the users table; the very next API call by that user reflects the
   change.
7. AC-7: The system refuses to remove `super_admin` from the last active
   super administrator and refuses to strip the acting administrator's own
   super-admin role.
8. AC-8: Role creation, role edits, permission changes, role assignments and
   user activation changes are written to `audit_logs` with actor, action,
   target and detail, and are readable at `GET /admin/audit` by `audit.read`.
9. AC-9: The reader panel shows only the sections allowed by the member
   permissions (`library.read`, `favorites.manage`, `wallet.read`,
   `orders.create`, `profile.edit`).
10. AC-10: Seeded demo accounts cover four roles, including one account with
    two roles (`reza@example.com`).

## Out of Scope

- Self-service role request/approval workflow.
- Per-book or per-publisher data scoping (row-level security). FEAT-007 adds
  publisher ownership later.
- Refresh tokens, session table and password reset (FEAT-001 deferred work).
- Playwright E2E installation (no new dependency without an ADR).

## Non-Functional Requirements

- Security: default deny; authorization resolved on the server from the
  database on every request; the client only hides menus.
- Integrity: `roles.key` and `permissions.key` are unique; `user_roles` and
  `role_permissions` are composite primary keys, so duplicates are impossible.
- Portability: standard SQL only (no SQLite-specific SQL), so the schema can
  move to PostgreSQL.
- Performance: a permission check is one indexed join; admin lists paginate or
  cap at 100 rows.
- Auditability: the trail is append-only through the API; no endpoint deletes
  audit rows.

## Open Questions

- Should `publisher` become a real role with book ownership? Deferred to
  FEAT-007 (publisher upload) and FEAT-017 (publisher profile).
- Should session/refresh tokens be stored per device? Deferred with FEAT-001.
