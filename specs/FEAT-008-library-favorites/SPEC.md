# SPEC.md — FEAT-008: Personal Library & Favorites

## User Story

As a signed-in reader,
I want my purchased books, my favorites and my reading progress in one place,
so that I can continue where I left off and keep a wish list.

## Acceptance Criteria

1. AC-1: `GET /api/v1/me/library` lists the caller's books with `bookId`, `progress`,
   `purchasedAt`, `lastReadAt` and the embedded book, newest purchase first.
2. AC-2: `GET /api/v1/me/favorites` lists favorite books; `POST /me/favorites` (body
   `{bookId}`) adds one and is idempotent; `DELETE /me/favorites/{bookId}` returns 204.
3. AC-3: Adding an unknown book returns 404; every endpoint returns 401 without a token.
4. AC-4: `PUT /api/v1/me/library/{bookId}/progress` stores 0–100, updates `lastReadAt` and
   returns the item; an unowned book returns 404 and an out-of-range value 422.
5. AC-5: `GET /api/v1/me/books/{bookId}/content` returns the text for an owned or free
   book and 403 for a paid book the caller does not own.
6. AC-6: All rows are scoped by the token's user id; a caller can never read another
   reader's library.
7. AC-7: The dashboard renders the library, favorites and progress from the API instead
   of the removed `data/account.ts` mock.

## Out of Scope

- Removing a purchased book from the library, refunds and lending.
- Automatic scroll-based progress tracking (FEAT-019 reader instrumentation).
- Sharing or exporting the library.

## Non-Functional Requirements

- Queries eager-load the book with `selectinload` (no lazy I/O in async handlers).
- The dashboard shows a Persian loading note and a Persian error banner instead of an
  empty page when the API is unreachable.

## Open Questions

- Should progress also be stored per chapter once FEAT-019 lands? Decide with the reader
  pagination design.

Last updated: 2026-11-28
