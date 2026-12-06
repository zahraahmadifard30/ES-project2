# ADR-0012: Ship a Text-Only Catalog

## Status
Accepted

## Context
`srs.md` and ADR-0010 modelled two book kinds, `text` and `audio`, and the
frontend surfaced a kind badge plus a kind filter. The product owner has now
asked for a site in the spirit of Ketabrah.com **without audiobooks**: the
launch catalog, the search filters and every card should describe text books
only. Keeping a second, empty kind would leave dead UI and a filter that always
returns nothing.

## Options Considered
1. Keep `BookKind` and only hide the audio filter — least code churn, but the
   data model and the cards still advertise a product line we do not sell, and
   `searchBooks({kind:'audio'})` would stay as untested-in-practice surface.
2. Keep `kind` with a single value `'text'` — type churn without benefit; every
   new book still has to restate a constant.
3. Remove `BookKind` and the `kind` field entirely, and drop the kind filter —
   the model matches the product, at the cost of touching the fixtures and three
   tests.

## Decision
We chose Option 3. `Book` loses `kind`, `BookKind` and `KindFilter` are deleted,
the card/detail badges show only the discount badge, and the search page filters
by price and subject. `b5` («اثر مرکب») and its review stay in the catalog as a
text title with a reworded description.

## Consequences
- Positive: one catalog shape, no empty filter, simpler search contract; the
  `Book` type stays the API boundary for FEAT-006.
- Negative: reintroducing audio later means a new ADR, a migration and a
  filter — intentionally explicit.
- Neutral: SRS requirement IDs that mention audio books are marked as descoped
  for this milestone in `Task-List.md`.

## References
- `srs.md` (book kinds), `docs/adr/0010-book-types-and-wallet.md`
- `specs/FEAT-005-book-detail/SPEC.md`, `specs/FEAT-004-search/SPEC.md`
