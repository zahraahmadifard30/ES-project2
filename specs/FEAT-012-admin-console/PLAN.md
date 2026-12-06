# PLAN.md — FEAT-006 + FEAT-012: Admin Console

## Backend Design
- `api/deps.py`: `get_current_admin` → 401 from `get_current_user`, then 403
  «این بخش فقط برای مدیران سایت است.» unless `user.role == "admin"`.
- `api/routes/admin.py` (prefix `/admin`, every route depends on
  `get_current_admin`):
  - `GET /stats` → `AdminStatsOut`: book/user/order/library-item counts, revenue
    (sum of paid order totals), five newest `AdminOrderOut`.
  - `GET /books` → `BookPage` using the same search/pagination filters as the
    public list.
  - `POST /books` → `BookOut`, id generated as `b{max numeric suffix + 1}`;
    `search_text` from `normalize_text(title author publisher)`; `content`
    defaults to sample + description + chapters.
  - `PUT /books/{id}` → `BookOut`; partial payload via `exclude_unset`, then
    recompute `search_text`.
  - `DELETE /books/{id}` → 204; 409 «این کتاب در سفارش‌ها ثبت شده است…» when an
    `order_items` row exists; otherwise favorites/library rows are removed first.
  - `GET /users` → list of `AdminUserOut` with `library_count` and `order_count`
    (two grouped count queries, no N+1).
  - `PATCH /users/{id}` → role and/or `is_active`; self-demotion or self-block
    returns 400.
- `schemas.py`: `AdminBookIn`, `AdminBookUpdate`, `AdminBookCreate`,
  `AdminUserOut`, `AdminUserUpdate`, `AdminOrderOut`, `AdminStatsOut`.
- `db/seed.py`: idempotent `ensure_admin_user` → `admin@example.com` /
  `admin12345`, role `admin`, empty wallet; called from `seed_database`.
- `main.py`: include the router under `/api/v1`.

## Frontend Design
- `api/admin.ts`: typed calls `fetchAdminStats`, `fetchAdminBooks`,
  `createAdminBook`, `updateAdminBook`, `deleteAdminBook`, `fetchAdminUsers`,
  `updateAdminUser`.
- `stores/auth.ts`: `isAdmin = computed(() => user?.role === 'admin')`.
- `router/index.ts`: `/admin` with `meta: { requiresAuth: true, requiresAdmin: true }`;
  the guard redirects guests to login and non-admins to `/`.
- `views/AdminView.vue`: sidebar sections; overview uses the existing
  `.stats-grid`/`.stat-card`; books and users use `.dash-table`; the book form is
  an inline panel with `FormField`; destructive actions ask for confirmation.
- `components/layout/AppHeader.vue`: show «مدیریت» only for admins.
- `assets/pages.css`: `.admin-toolbar`, `.admin-form`, `.admin-actions`,
  `.role-select`, `.badge-blocked` on top of the current tokens.
- Revision 2 (2026-11-29): the console shell is `views/AdminView.vue` +
  `assets/admin.css` only. `.console` is a two-column grid whose first column is
  the sticky dark `.console-panel` (brand header, `console-group` labels,
  `console-item` rows with icon, label and a `console-badge` counter, a
  `console-foot` chip with `console-logout`); `.console-main` only adds page
  padding on top of `.dash-main`. Counters reuse `fetchAdminStats` (no new call),
  account links use `RouterLink`, and sign-out clears the store then routes to
  `/login`. `.dash-sidebar` (FEAT-022) is untouched.

## Test Plan (TDD)
`backend/tests/test_admin.py` (written first, Red):
1. Every admin route is 401 without a token and 403 for a normal user.
2. Stats return the seeded totals; a purchase moves revenue, order count and the
   recent-orders list.
3. Books list supports search and pagination.
4. Create generates `b13`, is publicly searchable, and rejects invalid payloads.
5. Update changes price/discount/search text; unknown ids are 404.
6. Delete removes the book; a book inside an order returns 409.
7. Users list carries roles and activity counts.
8. PATCH promotes a user to admin (who can then open `/admin/stats`), blocks a
   user (login 403, old token 401) and refuses self-demotion.
`frontend/tests/unit/AdminView.spec.ts` (written first, Red): stats cards and
recent orders, books table + search, create/update/delete calls, users table +
role change + block, API error banner, sidebar `aria-current`.

## Migration/Deployment Notes
- `create_all` adds no columns, so the existing `dev.db` keeps working; the seed
  inserts the admin account on the next start.
- Demo credentials: `admin@example.com` / `admin12345` (documented in README).

## Risks & Mitigations
- Deleting books could orphan order items → explicit 409 guard.
- A last admin locking themselves out → self-demotion/block is refused.
- Search text drifting after edits → recomputed in create and update.
- Frontend guard is bypassable → every route re-checks the role server-side.
