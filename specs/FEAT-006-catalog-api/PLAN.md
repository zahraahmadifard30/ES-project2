# PLAN.md — FEAT-006: Catalog Read API & Demo Seed

## Backend Design

- `Book` model: catalog fields plus `content` (reading text) and `search_text`
  (normalized `title author publisher`), both excluded from list responses.
- `app/services/search.py`: `normalize_text` (harakat, bidi marks, Arabic letter folds,
  whitespace) and `search_tokens`; each token becomes a `LIKE` condition on `search_text`.
- `app/api/routes/books.py`: `list_books` (filters + `offset/limit`), `get_book`
  (ownership and favorite flags from the optional user, `content` only when readable),
  `home` (four sections derived from the `is_*` flags) and `categories`.
- `app/db/seed.py`: twelve books mirroring `frontend/src/data/books.ts`, generated reading
  text from the sample plus the table of contents, idempotent by primary key.
- Lifespan in `app/main.py` creates the schema, seeds the catalog and the demo account.

## Frontend Design

- `src/api/catalog.ts`: `fetchBooks`, `fetchBook`, `fetchHomeSections`, all typed and
  camelCase; a transport failure answers from `src/data/books.ts` (ADR-0013).
- `HomeView` starts from the bundled sections and swaps in `/home`.
- `SearchView` starts from the local matches, then queries the API with the URL filters
  and renders the server total.
- `BookDetailView` starts from the bundled book, then fetches the detail with ownership
  and favorite flags.

## Test Plan (TDD)

- `backend/tests/test_books.py` (14): pagination, title search, Arabic-letter fold, ZWNJ
  token, category/price filters, empty result, detail for guest/free/owner, 404, home
  order, categories.
- `backend/tests/unit/test_search.py` (4): normalization and tokenization.
- Existing frontend specs keep passing because the bundled catalog remains the first paint.

## Migration Notes

Seeding runs on every startup and only inserts missing ids, so it is safe to restart with an
existing `dev.db`. Production data must be loaded through the admin CRUD (FEAT-006 full).

## Risks & Mitigations

- Persian normalization drift between `frontend/src/utils/search.ts` and the backend: both
  implementations are covered by their own tests and produce the same results for the
  seeded catalog.
- Python-side filtering would not scale; the filter is pushed into SQL via `search_text`.

Last updated: 2026-11-28
