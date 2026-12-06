# SPEC.md — FEAT-004: Book Search & Filtering

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`), mock catalog data
Status: Approved — Gates 2/3 complete (2026-11-24)
Requirements (SRS «ویژگی‌های کلی سایت / کشف و جستجوی کتاب»):
- جستجو بر اساس نام کتاب، نام نویسنده، نام ناشر
- فیلتر نتایج بر اساس نوع (متنی/صوتی)، قیمت (رایگان/پولی)، موضوع
Trace IDs: REQ-GEN-03 (search), REQ-GEN-04 (type/price/subject filters)

---

## User Story

As a visitor, I want to search the catalog by book title, author or publisher
and narrow the results by type, price and subject, so that I can find a book
without browsing every section.

---

## Acceptance Criteria

1. **AC-01 (Entry point):** The public header contains a search form
   (`role="search"`) with a Persian placeholder and a «جستجو» button, available
   on the home page and the search page. Submitting with text navigates to
   `/search?q=<text>`; submitting empty navigates to `/search`.
2. **AC-02 (Matching):** A result matches when **every** query token appears in
   the normalized title, author or publisher (tokens may span fields, e.g.
   `گابریل مارکز` matches author «گابریل گارسیا مارکز»).
3. **AC-03 (Normalization):** Matching ignores leading/trailing spaces, repeated
   spaces, Arabic vs Persian letters (`ي`/`ی`, `ك`/`ک`, `ة`/`ه`, `أ`/`ا`) and
   ZWNJ. `كيمياگر` finds «کیمیاگر»، `پرفروش‌ها` and `پرفروشها` are equivalent.
4. **AC-04 (Filters):** Three filters, each with «همه» as the default:
   نوع (همه/متنی/صوتی)، قیمت (همه/رایگان/پولی)، موضوع (the five SRS
   categories). They combine with the text query (AND).
5. **AC-05 (URL state):** Filters and query live in the URL
   (`?q=…&kind=audio&price=free&category=علمی`); changing a filter updates the
   URL through the router without a page reload, and reloading the URL restores
   the same result set. `all`/empty values are omitted from the URL.
6. **AC-06 (Results):** Results render as `BookCard` in a grid and each card
   still links to `/books/{id}`. A result count in Persian digits renders as
   «<n> کتاب یافت شد».
7. **AC-07 (Empty state):** When nothing matches, the page shows
   «کتابی با این مشخصات پیدا نشد.» and no cards.
8. **AC-08 (A11y):** One `<h1>` («جستجوی کتاب»), labelled filter controls,
   the header input is a `searchbox`, and the result count is announced via
   `aria-live="polite"`.
9. **AC-09 (No network):** Search runs entirely over the local catalog module;
   zero HTTP requests.

---

## Out of Scope

- Backend search endpoint and PostgreSQL FTS (FEAT-006 / ADR-0006).
- Sorting controls, pagination, infinite scroll, saved searches.
- Search by translator, ISBN, description or TOC (needs the FEAT-005 model).
- Autocomplete/suggestions and search analytics.
- Fuzzy typo tolerance beyond letter normalization.

---

## Non-Functional Requirements

- **Performance:** filtering 12 books is synchronous and under 5 ms; no
  debounce needed, and typing must not re-query any service.
- **No new dependency** (ADR-0011 stack only).
- **Theming/a11y:** tokens only, visible focus, native `<select>` controls so
  keyboard and screen-reader behaviour is retained.
- **Testability:** pure search logic separated from the view and unit-tested.

---

## Open Questions

- Q1: Where does the publisher field come from? **Decision:** add
  `publisher: string` to the `Book` boundary type now; it is already needed by
  the SRS and by FEAT-005.
- Q2: Should an empty query with filters return everything matching the
  filters? **Decision:** yes — filters stand alone.

---

## References

- `srs.md` §ویژگی‌های کلی سایت (جستجو، فیلترها)
- `docs/REQUIREMENTS-TRACE.md` REQ-GEN-03, REQ-GEN-04
- `specs/FEAT-003-home-page/SPEC.md` (catalog data, `BookCard`)
- `AGENTS.md` §3 gates, §4.3 frontend tests
