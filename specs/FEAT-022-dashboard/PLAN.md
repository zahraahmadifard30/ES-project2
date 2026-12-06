# PLAN.md — FEAT-022: User Dashboard (پنل کاربری)

## Backend Design
None in this slice. The dashboard reads `src/data/account.ts`, whose interfaces
(`OwnedBook`, `WalletTransaction`, `Order`) are the future API boundary; FEAT-008,
FEAT-009, FEAT-010 and FEAT-019 replace the module with endpoints shaped like
those interfaces.

## Frontend Design
- `views/DashboardView.vue`: single view with a `ref<SectionId>` for the active
  section, sidebar buttons and conditional sections; no nested routes, so the
  state survives without a server round trip.
- `data/account.ts`: profile, three owned books (45 %, 100 %, 12 %), three
  favorites (`b2`, `b7`, `b12`), wallet balance and transactions, two orders.
- Reuses `BookCard` for favorites, `getBook()` for catalog lookups, and
  `formatPrice`/`formatNumber` for Persian output.
- `router`: add `/dashboard`; `/library` becomes a redirect; `LoginView` pushes
  `/dashboard` after a successful mock login.
- Styles: `.dashboard`, `.dash-sidebar`, `.stat-card`, `.dash-table`,
  `.progress-track` appended in `assets/pages.css`, all built on the existing
  light/dark tokens (`--surface`, `--line`, `--primary-soft`, …).

## Test Plan (TDD)
`tests/unit/DashboardView.spec.ts` (written first, Red):
1. Sidebar exposes the six entries in order and one `h1`.
2. Overview counters and wallet balance render in Persian digits.
3. «کتابخانه من» shows owned books with `۴۵٪`-style progress.
4. «علاقه‌مندی‌ها» renders only `/books/b2`, `/books/b7`, `/books/b12`.
5. «کیف پول» shows the balance and a transaction title.
6. «سفارش‌ها» shows both Persian status labels.
7. «حساب کاربری» shows email and phone.
8. `aria-current="page"` follows the active entry.
`tests/unit/LoginView.spec.ts` updated to expect `/dashboard`.

## Migration/Deployment Notes
None. `/library` keeps working through the router redirect.

## Risks & Mitigations
- Mock data drifting from the catalog → `getBook()` returns `undefined` for
  unknown ids; the view filters those out instead of crashing.
- Two `heading level 2` with the same label as a sidebar button → tests query by
  role, not by text.
