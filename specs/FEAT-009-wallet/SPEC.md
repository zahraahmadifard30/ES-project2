# SPEC.md — FEAT-009: Wallet (simulated)

## User Story

As a signed-in reader,
I want a wallet balance with a transaction history that I can top up,
so that I can pay for books without leaving the platform.

## Acceptance Criteria

1. AC-1: `GET /api/v1/me/wallet` returns `{balance, transactions}` for the caller,
   newest transaction first.
2. AC-2: `POST /api/v1/me/wallet/topup` (body `{amount}`) increases the balance, appends a
   «شارژ کیف پول» transaction and returns the new wallet.
3. AC-3: `amount` must be a positive integer up to 10,000,000; anything else is 422.
4. AC-4: A user without a wallet row gets one lazily with a zero balance.
5. AC-5: The dashboard shows the balance, the history and a working top-up form.
6. AC-6: Money is stored as integer Toman; no floating-point arithmetic on balances.

## Out of Scope

- A real payment gateway (REQ-USR-01 v1 is wallet-only).
- Withdrawals, refunds and transferring balance between users.
- Admin adjustments to a user's wallet (FEAT-012).

## Non-Functional Requirements

- Balance changes and their transaction row are written in one commit.
- Every endpoint is 401 without a token and scoped to the token owner.

## Open Questions

- Should a top-up above a monthly cap be refused? Decide with FEAT-014 promotions.

Last updated: 2026-11-28
