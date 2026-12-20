# SPEC.md — FEAT-006: Catalog Read API & Demo Seed

> Admin CRUD for the catalog (REQ-ADM-06, REQ-ADM-07, REQ-ADM-10) stays out of scope here;
> this revision exposes the read side the public pages need.

## User Story

As a visitor,
I want the home page, the search page and a book detail page to be served by the API
instead of a hard-coded module,
so that the catalog can later be edited by an admin without a frontend release.

## Acceptance Criteria

1. AC-1: `GET /api/v1/books` returns `{items, total, page, pageSize}` and defaults to the
   first 12 books.
2. AC-2: `q` matches title, author or publisher, and is insensitive to Arabic/Persian
   letter variants (ي/ك), harakat, ZWNJ and whitespace.
3. AC-3: `category` filters by subject; `price=free|paid` filters by price; an unknown
   query returns an empty page with `total: 0`.
4. AC-4: `GET /api/v1/books/{id}` returns the full record; unknown ids return 404 with a
   Persian message.
5. AC-5: Paid book text is only included when the caller owns the book (or it is free).
6. AC-6: `GET /api/v1/home` returns the four curated sections in the order
   New → Bestsellers → Discounted → Special Offers.
7. AC-7: `GET /api/v1/categories` returns the five subjects used by the catalog.
8. AC-8: A fresh database is seeded with the twelve demo books on startup, idempotently.

## Out of Scope

- Creating, editing or deleting books (admin UI and endpoints).
- Category management, tags, approval workflow (FEAT-002, FEAT-006, FEAT-013).
- Full-text ranking; results are ordered by `created_at, id`.

## Non-Functional Requirements

- Responses are camelCase and reuse the frontend `Book` shape.
- A page query must stay under 200 ms with 12 books and under 500 ms with 10,000 books
  (the `search_text` column keeps the filter in SQL).
- No secrets or internal columns (`search_text`) are exposed.

## Open Questions

- When the catalog grows, should `search_text` become a generated column with a trigram
  index (PostgreSQL) instead of a plain text column? Decide with FEAT-006 admin CRUD.

Last updated: 2026-11-28
