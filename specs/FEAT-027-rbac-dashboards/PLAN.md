# PLAN.md — FEAT-027: Role-Based Dashboards, Roles and Permissions

## Backend Design

### Schema (ADR-0015)

- `permissions(id, key UNIQUE, label, group_name, description)` — the catalog
  is code-defined in `app/core/permissions.py` and mirrored on seed so a fresh
  database always matches the code.
- `roles(id, key UNIQUE, name, description, is_system, is_active, created_at)`.
- `role_permissions(role_id, permission_id)` — composite primary key.
- `user_roles(user_id, role_id, assigned_at, assigned_by_id)` — composite
  primary key; `assigned_by_id` records who granted the role.
- `audit_logs(id, actor_id, actor_email, action, entity_type, entity_id,
  detail, created_at)`.

`users.role` stays as the legacy display column and is mirrored from the role
set (`admin` when the account holds a console role, otherwise `user`).

### Services

`app/services/rbac.py`:

- `role_keys_for(session, user)` and `permission_keys_for(session, user)` —
  indexed joins over the assignment tables; inactive roles grant nothing.
- `require_permission(*keys)` — FastAPI dependency factory returning `403`
  with «شما مجوز لازم برای این عملیات را ندارید.» when none of the keys is
  held. One singleton per key is created at import time in `admin.py`.
- `record_audit(...)` — appends to `audit_logs` inside the caller's
  transaction so an action and its trail commit together.

### Endpoints

| Method | Path | Permission |
|--------|------|-----------|
| GET | `/admin/stats` | `stats.read` |
| GET/POST/PUT/DELETE | `/admin/books…` | `books.read/create/update/delete` |
| GET | `/admin/users` | `users.read` |
| PATCH | `/admin/users/{id}` | `users.update` |
| PUT | `/admin/users/{id}/roles` | `users.roles.manage` |
| GET | `/admin/permissions` | `roles.read` |
| GET/POST/PATCH/DELETE | `/admin/roles…` | `roles.read` / `roles.manage` |
| PUT | `/admin/roles/{id}/permissions` | `roles.manage` |
| GET | `/admin/audit` | `audit.read` |

Guards: `super_admin` permissions are immutable; system roles cannot be deleted
or deactivated; a role assigned to users cannot be deleted; the last active
super administrator cannot be demoted; an administrator cannot drop their own
super-admin role.

### Seed

`seed_rbac()` mirrors the catalog and links the default permission set to each
role once. It assigns `super_admin` to existing `admin` rows, `member` to
regular users, and gives `reza@example.com` both `content_manager` and
`support_agent` to demonstrate a multi-role account.

## Frontend Design

- `api/rbac.ts` — typed calls for roles, permissions, matrix edits, user-role
  assignment and the audit log.
- `stores/auth.ts` — `permissions`, `roles`, `can(permission)` and a
  permission-derived `isAdmin`. Sessions stored before RBAC carry no
  permission list and keep their previous behaviour.
- `views/AdminView.vue` — section table carries the permission it needs; the
  sidebar is built from `visibleSections`. New sections:
  - «نقشها و مجوزها»: role table (permission/user counts, status), new-role
    form, grouped permission checkboxes (`fieldset` per permission group).
  - «تاریخچهٔ فعالیت»: read-only table of audit entries with Persian action
    labels.
  - Users table gains a role-chip column and a «نقشها» button opening a
    multi-checkbox assignment form.
- `views/DashboardView.vue` — reader menu entries filtered by member
  permissions.
- `assets/admin.css` — permission group/grid styling.

## Test Plan (TDD)

Backend (`tests/test_rbac.py`, written before implementation):

1. member denied admin panel (`403`, Persian message).
2. `/auth/me` reports roles and permissions for a two-role account and a member.
3. content-manager/support-agent split: catalog write allowed, roles denied.
4. role lifecycle: create → patch → replace permissions → delete.
5. validation: duplicate key `409`, unknown permission `422`.
6. system guards: `super_admin` permissions locked `400`, system role delete `409`.
7. assigning roles changes API access on the next request.
8. unknown role key `422`; last super admin demotion `400`.
9. audit entry written for a role change (actor, action, entity, detail).
10. permission catalog exposed for the matrix.

Frontend:

- `tests/unit/authPermissions.spec.ts` — `can`, `isAdmin`, legacy sessions.
- `tests/unit/AdminView.spec.ts` — five-section menu, permission-filtered menu,
  role list + matrix save, multi-role assignment, audit table.

## Migration Notes

`create_all` adds the five new tables to an existing SQLite `dev.db` on the
next start; `seed_rbac()` fills them and back-fills role assignments from
`users.role`. No column was removed, so old clients keep working. A PostgreSQL
deployment needs the same tables plus indexes (see `DATABASE-DESIGN.md`).

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Frontend-only checks (hidden menus) | Every endpoint declares `require_permission`; tests call the API as a member. |
| Locking everyone out by removing super admin | Last-super-admin guard plus self-demotion guard, covered by tests. |
| Editing `super_admin` breaks the system | Its permission set is immutable. |
| Legacy `users.role` diverging from roles | The role set is the source of truth; every write mirrors the column. |
| Duplicate role/permission rows | Composite primary keys on both join tables. |
