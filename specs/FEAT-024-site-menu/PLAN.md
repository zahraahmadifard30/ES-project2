# PLAN.md — FEAT-024: Site Navigation Menu

## Backend Design
None. Category links reuse the URL-driven `/search?category=` contract from
FEAT-004, so the menu needs no API of its own.

## Frontend Design
- `components/layout/AppHeader.vue`: `menuOpen` ref, «دسته‌بندی‌ها» button with
  `aria-expanded`/`aria-controls="category-menu"`, panel built from the
  `categories` export, category links using
  `RouterLink :to="{ path: '/search', query: { category } }"` and closing the
  panel on click; quick links to `/about`, `/contact`; «پنل من» button.
- `components/layout/AppFooter.vue`: three-column grid with quick links and
  support channels; `nav` labelled «دسترسی سریع».
- `assets/pages.css`: `.site-nav`, `.nav-link`, `.nav-menu`, `.footer-grid`,
  `.footer-col`, `.footer-copy`; all colours from `--surface`, `--line`,
  `--hover`, `--muted`, `--primary`.
- No router change is needed beyond the FEAT-022/023 routes the menu points to.

## Test Plan (TDD)
`tests/unit/AppHeader.spec.ts` (Red first):
1. Brand plus the three main-menu links resolve to `/`, `/about`, `/contact`.
2. «دسته‌بندی‌ها` starts closed (`aria-expanded="false"`), opens with five
   category links and «همه کتاب‌ها», all pointing at `/search`.
3. Clicking a category closes the panel (`aria-expanded="false"`).
4. «پنل من» points at `/dashboard` and «ورود» still points at `/login`.

## Migration/Deployment Notes
None; the header is shared, so the menu lands on every existing page at once.

## Risks & Mitigations
- Absolutely-positioned panel clipped by the sticky header → header keeps
  `overflow: visible` (default) and the panel is `position: absolute` inside a
  relatively positioned wrapper.
- Tests that render whole pages now see menu links too → new assertions are
  scoped with `within(nav)` or `getAllByRole`.
