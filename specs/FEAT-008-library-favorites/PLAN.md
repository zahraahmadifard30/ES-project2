# PLAN.md — FEAT-008: Personal Library & Favorites

## Backend Design

- Models `LibraryItem` (unique `user_id + book_id`, `progress`, `purchased_at`,
  `last_read_at`) and `Favorite` (unique pair), both cascading on user deletion.
- `app/api/routes/me.py`: library, favorites (list/add/remove), progress and content
  handlers, all depending on `get_current_user`; every query filters by `user.id`.
- Content access rule lives in `read_book`: owned row or `book.price == 0`, otherwise 403.
- The demo account is seeded with three library rows (b1 45%, b9 100%, b3 12%) and three
  favorites (b2, b7, b12) so the dashboard has data on first launch.

## Frontend Design

- `src/api/account.ts` exposes `fetchLibrary`, `fetchFavorites`, `addFavorite`,
  `removeFavorite`, `saveProgress`, `fetchBookContent`.
- `DashboardView` loads library/favorites/wallet/orders together with `Promise.all`,
  keeps a `isLoading` / `loadError` pair and offers an «ادامهٔ مطالعه» link per item.
- `BookDetailContent` toggles favorites through `BookDetailView` and shows ownership as a
  «خواندن کتاب» link instead of the purchase button.
- `data/account.ts` was deleted; `data/books.ts` remains only as the public fallback.

## Test Plan (TDD)

- `backend/tests/test_library.py` (9): 401 guard, seeded library, favorite toggle, unknown
  book, progress persistence, unowned progress, range validation, content 403/200.
- `frontend/tests/unit/DashboardView.spec.ts` (9): counters, library, favorites, wallet,
  top-up, orders, account, `aria-current`.

## Migration Notes

Rows are created by the purchase flow (FEAT-010) and by the demo seed. Deleting a user
cascades to their library and favorites; deleting a book is blocked by the admin CRUD
decision in FEAT-006.

## Risks & Mitigations

- Async lazy-loading raises `MissingGreenlet`; every relationship read uses
  `selectinload` or is loaded before `commit`.
- A stale client can send a progress value for a book removed from the library; the
  endpoint returns 404 and the UI keeps the previous value.

Last updated: 2026-11-28
