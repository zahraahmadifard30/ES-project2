# PLAN.md — FEAT-010: Purchase Flow (wallet-based)

## Backend Design

- `Order` (`user_id`, `total`, `status`, `created_at`) and `OrderItem` (`order_id`,
  `book_id`, `price` snapshot).
- `purchase()` in `app/api/routes/me.py`: load the books → reject owned/unknown ids →
  sum `final_price()` → check the wallet → debit → append the transaction, the order with
  its items and the library rows → one `commit`.
- `final_price()` lives on the model and mirrors the frontend `finalPrice()` rounding for
  the seeded discounts (20% on b1, 15% on b4, 10% on b11).
- Order codes are `ORD-{1000 + id}` for display.

## Frontend Design

- `purchase(bookIds)` in `src/api/account.ts`; `BookDetailView.buy()` awaits it, flips
  `isOwned` and pushes `/read/{id}`.
- The button shows «در حال خرید…» while pending; the API message (e.g. insufficient
  balance) is rendered in a `role="alert"` paragraph.
- The dashboard orders table renders `code`, date, item count, total and status.

## Test Plan (TDD)

- `backend/tests/test_wallet_purchase.py` (7 purchase tests): success, discounted total,
  insufficient balance, duplicate purchase, free book, unknown book, order listing.
- `frontend/tests/unit/BookDetailView.spec.ts` keeps the guest path; the buy path is
  covered by the API tests plus the reader redirect.

## Migration Notes

Prices are snapshotted into `order_items`, so later catalog price changes never rewrite
history. There is no idempotency key column; repeated requests are stopped by the
ownership check.

## Risks & Mitigations

- Race between two simultaneous purchases of the same book: the unique
  `(user_id, book_id)` constraint on `library_items` rejects the second insert; the
  resulting error must be mapped to 409 (tracked for the PostgreSQL cut-over).
- Wallet overdraw under concurrency: planned `SELECT … FOR UPDATE` on the wallet row.

Last updated: 2026-11-28
