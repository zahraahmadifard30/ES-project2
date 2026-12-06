# SPEC.md — FEAT-005: Book Detail Page

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`), mock catalog + mock reviews
Status: Approved — Gates 2/3 complete (2026-11-24)
Requirements (SRS «صفحه جزئیات کتاب» و «مشاهده نظرات سایر کاربران»):
عنوان، نویسنده، مترجم، ناشر، قیمت، امتیاز کاربران، معرفی، فهرست مطالب، نمونه
Trace IDs: REQ-GEN-05 (detail page), REQ-GEN-06 (read other users' reviews)

---

## User Story

As a visitor, I want a complete detail page for a book, so that I can decide
whether to read it before signing in to buy it.

---

## Acceptance Criteria

1. **AC-01 (Identity):** `/books/{id}` renders the title as the only `<h1>`,
   plus author, publisher and — when present — translator, exactly for the book
   with that id.
2. **AC-02 (Rating):** The page shows the average rating as «<rating> از ۵»
   with Persian digits, five star glyphs (`aria-hidden`), and the number of
   ratings as «(<n> امتیاز)».
3. **AC-03 (Price):** The current price renders in Toman; a discounted book
   also shows the pre-discount price struck through and the «٪ تخفیف» badge; a
   free book shows «رایگان».
4. **AC-04 (Content):** Three sections render below the header block:
   «معرفی» (description), «فهرست مطالب» (ordered list of TOC entries) and
   «نظرات کاربران».
5. **AC-05 (Sample):** A «نمونه» button with `aria-expanded` toggles an inline
   «نمونه کتاب» panel that shows the sample text; it starts collapsed.
6. **AC-06 (Reviews):** Reviews for the book render as a list with reviewer
   name, rating and text; a book with no reviews shows
   «هنوز نظری برای این کتاب ثبت نشده است.».
7. **AC-07 (Purchase entry):** A primary «ورود برای خرید» link points to
   `/login` (purchase and personal library are FEAT-010/FEAT-008).
8. **AC-08 (Breadcrumb):** A breadcrumb shows «خانه» (`/`), the book's category
   (link to `/search?category=<category>`) and the title.
9. **AC-09 (Unknown id):** An unknown id renders `<h1>کتاب پیدا نشد.</h1>` with
   a link back to `/`, and no book content.
10. **AC-10 (No network):** Everything renders from local modules; zero HTTP
    requests.

---

## Out of Scope

- Buying, wallet, personal library, favourites (FEAT-008/009/010).
- Writing/submitting a review (FEAT-011) and moderation (FEAT-015).
- Real sample files, PDF/EPUB previews and the reader (FEAT-018).
- Backend catalog endpoints (FEAT-006).
- Related books, "other books by this author" and recommendations.

---

## Non-Functional Requirements

- **Responsive:** two columns on desktop, single column under 640 px, cover
  capped in height on mobile.
- **Accessibility:** landmark structure, one `<h1>`, section `<h2>`s, list
  semantics for TOC and reviews, `aria-expanded` on the sample toggle, stars
  decorative.
- **Theming:** tokens only; readable in both light and dark (FEAT-021).
- **No new dependency** (ADR-0011 stack).

---

## Open Questions

- Q1: Do reviews need pagination? **Decision:** no; the mock set is small and
  FEAT-011 owns the real list.
- Q2: Where do translator/description/TOC/sample live? **Decision:** on the
  `Book` boundary type so FEAT-006 can serve them without a second shape.

---

## References

- `srs.md` §ویژگی‌های کلی سایت (صفحه جزئیات کتاب، نظرات)
- `docs/REQUIREMENTS-TRACE.md` REQ-GEN-05, REQ-GEN-06
- `specs/FEAT-003-home-page/SPEC.md`, `specs/FEAT-004-search/SPEC.md`
- `AGENTS.md` §3 gates, §4.3 frontend tests
