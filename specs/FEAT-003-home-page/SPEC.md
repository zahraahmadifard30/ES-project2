# SPEC.md — FEAT-003: Home Page & Curated Sections

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`), mock catalog data
Status: Approved — Gates 2/3 complete (2026-11-24)
Requirements: REQ-GEN-01 (curated home sections), REQ-GEN-02 (subject
categories), REQ-GEN-04 (text/audio and free/paid labels, display only)

---

## User Story

As a visitor, I want to land on a home page that shows curated book sections
(new, bestsellers, discounted, special offers), so that I can discover books
before I register or log in.

---

## Acceptance Criteria

1. **AC-01 (Shell):** `/` renders the home page; the header shows the brand
   «کتابخانه دیجیتال» (link to `/`) and a «ورود» link to `/login`. Layout is
   RTL Persian, same design tokens as the login screen, and works in light and
   dark themes.
2. **AC-02 (Sections):** Exactly four curated sections render, in this order,
   as `<h2>` headings: «تازه‌ها»، «پرفروش‌ها»، «تخفیف‌دار»، «پیشنهاد ویژه».
   A section with no books is not rendered.
3. **AC-03 (Card content):** Each book card shows the title, the author, a kind
   badge («متنی» / «صوتی»), and the price in Toman with Persian digits
   (`fa-IR`). A price of zero renders «رایگان».
4. **AC-04 (Discount):** A discounted card shows a «٪ تخفیف» badge with the
   Persian percentage and the pre-discount price struck through next to the
   final price.
5. **AC-05 (Navigation):** Every card is a link to `/books/{id}` that works
   without a full page reload. The detail page itself belongs to FEAT-005; here
   `/books/{id}` renders a stub that confirms the id and links back home.
6. **AC-06 (Data-driven):** Sections come from `src/data/books.ts`
   (`isNew`, `isBestseller`, `discountPercent`, `isSpecialOffer`) and every
   book belongs to one of the five REQ-GEN-02 categories: رمان، روانشناسی،
   علمی، کودک، مجلات.
7. **AC-07 (No network):** Rendering the page performs no HTTP request.
8. **AC-08 (A11y):** One `<h1>`, one `<header>`, one `<main>`, book titles are
   `<h3>` inside their section, cards are real links with visible focus, and
   decorative cover art is `aria-hidden`.
9. **AC-09 (Responsive):** The card grid reflows from one column on narrow
   screens to multiple columns on desktop, without horizontal scrolling at
   360 px width.

---

## Out of Scope

- Backend catalog API (FEAT-006) and admin curation of sections (REQ-ADM-13,
  open part of FEAT-003 — tracked in `Task-List.md`).
- Category filtering and search (FEAT-004), book detail content (FEAT-005).
- Pagination, infinite scroll, recommendations, personalized sections.
- Real cover photographs. Covers are generated in CSS from the book's subject palette, and the home hero uses one generated illustration (revision 2026-11-28).
- Auth wiring: `/login` and `/library` behave exactly as FEAT-020 defined.

---

## Non-Functional Requirements

- **No new dependency**: Vue 3 + Router + Pinia + Vitest only (ADR-0011).
- **Performance:** initial home render under 50 ms in jsdom; no image requests.
- **Accessibility:** semantic landmarks, keyboard-reachable links, visible
  focus ring (shared `:focus-visible` rule).
- **Theming:** all colours from CSS custom properties; no hard-coded hex values
  in components.
- **Testability:** each AC maps to at least one Vitest assertion.

---

## Open Questions

- Q1: Should the number of books per section be limited? **Decision:** no
  limit in this slice; every matching book renders (mock set is 12 books).
- Q2: Should `/` stay reachable for signed-in users? **Decision:** yes; the
  home page is public. Personalised redirects belong to FEAT-008.

---

## References

- `docs/REQUIREMENTS-TRACE.md` §2 (REQ-GEN-01, REQ-GEN-02, REQ-GEN-04)
- `docs/architecture/SAD.md` §3.2 (frontend layers)
- `AGENTS.md` §3 (gates), §4.3 (frontend tests)
- FEAT-020 (design tokens, `AuthShell`, `FormField`, router foundation)
