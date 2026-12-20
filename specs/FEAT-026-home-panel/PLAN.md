# PLAN.md — FEAT-026: Home Panel, Split Dashboards & Ketabrah Catalog

## Backend Design

- `app/db/seed.py`: add `_KETABRAH` (50 tuples: title, author, category, price,
  discount, description). `_ketabrah_rows()` turns each into a `Book` row with
  `id="kbNN"`, publisher «انتشارات کتابراه», a sample derived from the first sentence of
  the description, a three-chapter TOC, deterministic rating/count and
  `is_new`/`is_bestseller`/`is_special_offer` flags so the curated sections stay full.
- `book_rows()` yields the 12 demo classics first, then the 50 imported rows, so the
  existing ids (`b1`…`b12`), demo library and search tests keep working.
- `seed_catalog()` is unchanged and therefore idempotent by id.
- No endpoint, schema or migration change: `/books`, `/home` and `/categories` serve the
  larger catalog as-is.

## Frontend Design

- `router/index.ts`: one guard rule — an authenticated request for `/` resolves to
  `/admin` for administrators and `/dashboard` for everyone else.
- `views/LoginView.vue`: the default post-login target becomes role-aware
  (`redirect` query → else `/admin` for admins, `/dashboard`).
- `components/layout/PanelShell.vue` (new, presentational): brand header, one `<nav>` with
  labelled groups, optional numeric badges, accent active state, account links and a
  footer chip with sign-out. Props: `panelLabel`, `title`, `subtitle`, `navLabel`,
  `groups`, `active`, `user`; emits `select` and `logout`.
- `views/AdminView.vue`: the hand-written `<aside>` is replaced by `PanelShell` with the
  same labels, icons and links, so the console keeps its markup contract (nav
  «منوی مدیریت», buttons نمای کلی/کتاب‌ها/کاربران, links پنل من and بازگشت به سایت).
- `views/DashboardView.vue`: `.dashboard`/`.dash-sidebar` are replaced by `.console` +
  `PanelShell` (groups: کتابخانه، خرید، حساب; badges from the loaded library, favourites
  and orders) while the six existing sections stay button-driven. Sign-out clears the
  session and returns to `/`.
- `views/HomeView.vue`: curated sections render at most 8 cards; a final «همهٔ کتاب‌ها»
  grid loads `pageSize: 50` from `/books`; hero counters use the API total and the
  lengths of the discounted/offer sections instead of the bundled mock.
- `assets/admin.css`: only additive tweaks; `.dash-sidebar` styles stay for compatibility.

## Test Plan (TDD)

Red first, then green:

- `backend/tests/test_books.py`: total becomes 62; new test asserts the 50 `kb*` ids,
  their publisher and that `/books?q=بیگانه` finds an imported title.
- `frontend/tests/unit/LoginView.spec.ts`: admin without `redirect` lands on `/admin`,
  reader still lands on `/dashboard`.
- `frontend/tests/unit/router.spec.ts`: guard sends a reader to `/dashboard`, an admin to
  `/admin` and leaves guests on the landing page.
- `frontend/tests/unit/DashboardView.spec.ts`: add group captions, numeric badges and the
  footer sign-out; existing six-entry and section tests keep passing.
- `frontend/tests/unit/HomeView.spec.ts`: five headings, the full-catalog grid renders
  book links, each curated section stays non-empty.
- `frontend/tests/unit/AdminView.spec.ts`: unchanged (regression cover for the shell
  extraction).

## Migration Notes

- New rows are plain inserts; an existing `dev.db` receives them on the next API start.
  To drop the old 12-book catalog entirely, delete `backend/dev.db` and restart.
- Imported metadata is factual (title/author/price observed on ketabrah.com on
  2026-11-29); descriptions, ratings and covers are demo content written for this project.

## Risks & Mitigations

- Duplicating panel markup → single `PanelShell`, admin tests act as the regression net.
- Long home page with 62 books → curated sections capped at 8 cards; full grid only at the
  bottom.
- Imported rows colliding with demo ids → `kbNN` prefix and idempotent insert by id.
