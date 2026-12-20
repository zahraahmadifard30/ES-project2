# SPEC.md — FEAT-010: Purchase Flow (wallet-based)

## User Story

As a signed-in reader with enough balance,
I want to buy one or more books with my wallet,
so that they appear in my library and I can start reading immediately.

## Acceptance Criteria

1. AC-1: `POST /api/v1/me/orders` with `{bookIds: [...]}` returns 201 with the order
   (`code`, `total`, `status`, `createdAt`, `bookIds`) and the new balance.
2. AC-2: The total is computed from the catalog, with the discount applied; the client
   never sends a price.
3. AC-3: Purchasing a book that is already in the library returns 409 and never charges.
4. AC-4: An unknown book id returns 404; an empty list is rejected with 422.
5. AC-5: A balance lower than the total returns 400, leaves the balance untouched and
   writes no order or transaction.
6. AC-6: A successful purchase debits the wallet, appends one negative transaction, writes
   the order with its items and adds one library row per book in a single commit.
7. AC-7: Free books (price 0) can be bought with a zero balance and add no transaction.
8. AC-8: `GET /api/v1/me/orders` lists the caller's orders newest first.
9. AC-9: On the book detail page the purchase button becomes «خواندن کتاب» after buying.

## Out of Scope

- Gateway payment, invoices, taxes and partial refunds.
- Buying on behalf of another user or gifting.
- Discount codes (FEAT-014).

## Non-Functional Requirements

- The whole purchase is one database transaction; a failure leaves no half-applied state.
- Repeating the request is safe because ownership is checked first (idempotent by state).

## Open Questions

- Should the order status start as `pending` until a gateway confirms it, once a gateway
  exists? For the wallet-only v1 it is written as `paid`.

Last updated: 2026-11-28
