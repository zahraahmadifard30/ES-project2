# PLAN.md — FEAT-009: Wallet (simulated)

## Backend Design

- `Wallet` (unique `user_id`, integer `balance`) and `WalletTransaction` (`wallet_id`,
  `title`, signed integer `amount`, `created_at`).
- `_wallet_for()` in `app/api/routes/me.py` creates a zero wallet on first use.
- `top_up` adds the amount and appends a transaction before a single `commit`.
- The demo account is seeded with 320,000 Toman and three transactions.

## Frontend Design

- `fetchWallet` / `topUp` in `src/api/account.ts`.
- `DashboardView` wallet section: balance card, top-up form (default 100,000 Toman,
  step 10,000), Persian notice, and a table of signed amounts with `−`/`+`.
- Wallet failures render the API message inline; the form stays usable.

## Test Plan (TDD)

- `backend/tests/test_wallet_purchase.py` (3 wallet tests): seeded balance and history,
  top-up, non-positive amount rejected.
- `frontend/tests/unit/DashboardView.spec.ts`: balance/history rendering and top-up.

## Migration Notes

Balances are never recalculated from transactions; a reconciliation job is out of scope.
Seeded transactions are demo data only.

## Risks & Mitigations

- Concurrent purchases could oversell the balance once PostgreSQL runs with multiple
  workers; the fix is a `SELECT … FOR UPDATE` on the wallet row (documented in FEAT-010).

Last updated: 2026-11-28
