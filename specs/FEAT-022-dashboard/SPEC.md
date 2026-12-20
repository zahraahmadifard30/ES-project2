# SPEC.md — FEAT-022: User Dashboard (پنل کاربری)

## Status
Approved

## User Story
As a signed-in reader, I want one dashboard that gathers my library, favorites,
wallet, orders and account details, so that I can continue reading and manage my
account without hunting through the storefront.

## Acceptance Criteria
1. AC-1: `/dashboard` renders the public header, a sidebar menu labelled
   «منوی داشبورد» with six entries (خلاصه، کتابخانه من، علاقه‌مندی‌ها، کیف پول،
   سفارش‌ها، حساب کاربری) and exactly one `h1` «داشبورد من».
2. AC-2: The default «خلاصه» section shows four counters: owned books, books in
   progress, favorites and wallet balance (Toman, Persian digits).
3. AC-3: «کتابخانه من» lists every owned book with its reading-progress
   percentage and a link to the book detail page.
4. AC-4: «علاقه‌مندی‌ها» reuses `BookCard` and links every favorite to `/books/:id`.
5. AC-5: «کیف پول» shows the current balance and the transaction history with
   credit/debit amounts.
6. AC-6: «سفارش‌ها» shows order id, date, total and a Persian status label.
7. AC-7: «حساب کاربری» shows name, email, phone and the light/dark toggle.
8. AC-8: The active sidebar entry carries `aria-current="page"`.
9. AC-9: `/library` redirects to `/dashboard`; a successful login lands on
   `/dashboard`.
10. AC-10: All data comes from the mock module `src/data/account.ts`; no network
    request is made. Every section is readable in both themes.

## Out of Scope
- Real purchases, payments, refunds or wallet charging (FEAT-009, FEAT-010).
- Reading-progress persistence (FEAT-019); the numbers are mock data.
- Editing the profile (backend is FEAT-001).
- Admin and publisher dashboards (FEAT-006, FEAT-007, FEAT-016).

## Non-Functional Requirements
- Persian copy, Persian digits, RTL layout.
- Sidebar entries are real buttons reachable by keyboard; the active entry is
  announced to assistive technology.
- No production dependency is added for this feature.

## Open Questions
- Which entry becomes the landing section once real data exists? Assumed
  «خلاصه» until FEAT-019 and FEAT-010 land.
