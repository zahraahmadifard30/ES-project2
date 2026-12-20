# Task-List.md — Feature Development Gate

> Rule: No implementation code may be written for a feature until its row
> shows SPEC.md and PLAN.md as done. Update this file before starting work
> on any new feature.

## Status Legend

| Symbol | Meaning |
|--------|---------|
| TODO | Not started |
| WIP | In progress |
| DONE | Complete / Approved |
| BLOCKED | Blocked |

---

## Feature Tracker

| ID | Feature | Priority | SPEC.md | PLAN.md | ADR | Tests | Impl | Status |
|----|---------|----------|---------|---------|-----|-------|------|--------|
| FEAT-001 | Authentication & Registration | P0 | DONE | DONE | ADR-0013 | DONE | DONE (v1 access token) | Done (v1) |
| FEAT-002 | Categories & Tags | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-003 | Home Page & Curated Sections | P1 | DONE | DONE | — | DONE | DONE (frontend + `/home` API) | Done |
| FEAT-004 | Book Search & Filtering | P0 | DONE | DONE | — | DONE | DONE (frontend + search API) | Done |
| FEAT-005 | Book Detail Page | P0 | DONE | DONE | — | DONE | DONE (frontend + detail API) | Done |
| FEAT-006 | Book Catalog Admin CRUD | P0 | DONE | DONE | ADR-0014 | DONE | DONE (admin API + console) | Done |
| FEAT-007 | Publisher Book Upload | P0 | TODO | TODO | TODO | TODO | TODO | Not started |
| FEAT-008 | Personal Library & Favorites | P0 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-009 | Wallet (simulated) | P0 | DONE | DONE | ADR-0010 | DONE | DONE | Done |
| FEAT-010 | Purchase Flow | P0 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-011 | Reviews & Ratings | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-012 | User Management (Admin) | P1 | DONE | DONE | ADR-0014 | DONE | DONE (list, role, block) | Done |
| FEAT-013 | Book Approval Workflow | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-014 | Discount Codes | P2 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-015 | Content Moderation | P2 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-016 | Reports & Analytics | P2 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-017 | Publisher Profile | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-018 | Reading Experience | P1 | DONE | DONE | ADR-0012 | DONE | DONE (text-only reader) | Done |
| FEAT-019 | Reading Progress Tracking | P2 | TODO | TODO | — | DONE | WIP (manual save) | WIP |
| FEAT-020 | Frontend: Login Page (Vue 3) | P0 | DONE | DONE | ADR-0011 | DONE | DONE | Done |
| FEAT-021 | Site-wide Light/Dark Theme Toggle | P1 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-022 | User Dashboard (پنل کاربری) | P1 | DONE | DONE | — | DONE | DONE (frontend) | Done (frontend) |
| FEAT-023 | About & Contact Pages | P2 | DONE | DONE | — | DONE | DONE (frontend) | Done (frontend) |
| FEAT-024 | Site Navigation Menu | P1 | DONE | DONE | — | DONE | DONE (frontend) | Done (frontend) |
| FEAT-025 | Runtime API Client & Token Session | P0 | DONE | DONE | ADR-0013 | DONE | DONE | Done |
| FEAT-026 | Home Panel, Split Dashboards & Ketabrah Catalog | P1 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-027 | RBAC Dashboards, Roles & Permissions | P0 | DONE | DONE | ADR-0015 | DONE | DONE (roles, matrix, audit, guards) | Done |
| FEAT-028 | End-to-End Browser Tests (Playwright) | P0 | DONE (test-plan §۳.۸) | DONE (test-plan §۳.۸) | ADR-0016 | DONE (frontend/e2e) | DONE | Done |

---

## SPEC.md Template

# SPEC.md — FEAT-XXX: Feature Name

## User Story
As a [role], I want [action], so that [benefit].

## Acceptance Criteria
1. AC-1: Testable statement
2. AC-2: Testable statement

## Out of Scope
- Excluded behavior

## Non-Functional Requirements
- Performance, Security, Accessibility

## Open Questions
- Question to resolve before planning

---

## PLAN.md Template

# PLAN.md — FEAT-XXX: Feature Name

## Backend Design
Endpoints, schemas, database changes, service logic.

## Frontend Design
Components, state (Pinia), API calls, routing.

## Test Plan (TDD)
Tests to write BEFORE implementation.

## Migration/Deployment Notes

## Risks & Mitigations

---

## Change Log

| Date | Change |
|------|--------|
| 2026-11-24 | FEAT-020 implemented with TDD (11 Vitest tests, all green). Vue 3 + Vite frontend scaffolded under `frontend/`; ADR-0011 records the toolchain and Vazirmatn dependency. |

| 2026-11-24 | FEAT-003 frontend slice: public home page, four curated sections (REQ-GEN-01), book cards with Toman/fa-IR prices, `/books/:id` stub; 12 new tests. Admin curation of sections (REQ-ADM-13) remains open. |

| 2026-11-24 | FEAT-004 frontend slice: header search, `/search` page with type/price/subject filters, Persian letter/ZWNJ normalization, `publisher` added to the `Book` type; 17 new tests. Backend search API remains open. |

| 2026-11-24 | FEAT-021: theme toggle extracted to `ThemeToggle.vue`, added to the public header (home/search/book detail) with the auth shell keeping its floating placement; 3 new tests. |

| 2026-11-24 | FEAT-005: book detail page (rating, price, sample toggle, TOC, reviews, breadcrumb, not-found) + `reviews.ts`; `Book` gains translator/description/toc/sample/rating/ratingCount; 9 new tests. |

| 2026-11-28 | FEAT-022: user dashboard (`/dashboard`) with overview counters, library reading progress, favorites, wallet, orders and account sections; `data/account.ts` is the mock boundary; `/library` now redirects and a successful login lands on the dashboard. 8 new frontend tests. |

| 2026-11-28 | FEAT-023: `/about` and `/contact` pages with story, values, statistics strip, validated contact form and support channels. 7 new frontend tests. |

| 2026-11-28 | FEAT-024: header «منوی اصلی» with a category dropdown and «پنل من», footer sitemap, quick links on every public page. 4 new frontend tests. |

| 2026-11-28 | ADR-0012: the catalog is text-only. `BookKind`, the `kind` field, the kind filter and every audiobook reference were removed (product decision: Ketabrah-like site without audiobooks). |

| 2026-11-28 | FEAT-003 revision 2 (visual): landing page is the home page with a generated hero illustration, eyebrow, calls to action and catalog counters; cards and the detail page now use `BookCover.vue` (category palette, spine, deterministic pattern) instead of a letter placeholder; browser title changed from «ورود به حساب» to «خانه»; 3 new tests. |

| 2026-11-28 | FEAT-001 v1: FastAPI auth (`/auth/register`, `/auth/login`, `/auth/me`) with argon2id hashing and HS256 access tokens, camel-case schemas, `/api/v1` prefix and CORS for the Vite dev server. 8 pytest tests. Refresh tokens, publisher sign-up and rate limiting are recorded as deferred in SPEC revision 2. |

| 2026-11-28 | FEAT-006 read API: SQLite/SQLAlchemy async models (`users`, `wallets`, `books`, `favorites`, `library_items`, `orders`, `order_items`), Persian-normalized `search_text`, `/books`, `/books/{id}`, `/home`, `/categories` and an idempotent 12-book seed. 18 pytest tests. |

| 2026-11-28 | FEAT-008: `/me/library`, `/me/favorites` (list/add/remove), reading progress and `/me/books/{id}/content`; the dashboard now loads library, favorites, wallet and orders from the API and `data/account.ts` was deleted. 9 pytest tests. |

| 2026-11-28 | FEAT-009 + FEAT-010: wallet balance and transaction history, top-up form, and a wallet-paid purchase flow (server-side discounted total, ownership guard, single transaction, order history). |

| 2026-11-28 | FEAT-018: `/read/:id` reading page with font-size and line-height controls, progress saving and a locked-book state; dashboard rows link to the reader. 4 Vitest tests. |

| 2026-11-29 | FEAT-006 + FEAT-012: admin console (`/admin`) with overview counters, book CRUD (id generation, recomputed Persian search text, 409 for books inside orders) and user management (list with activity counts, role change, block/activate, self-lock protection). Admin-only routes guarded by server-side `get_current_admin`; ADR-0014 records the decision. 16 pytest + 9 Vitest tests. |

| 2026-11-29 | FEAT-012 revision 2 (visual): the admin console gets a dark right-hand panel like the reference dashboard — brand header, grouped menu («مدیریت کتابخانه» with book/user counters as badges, «حساب» with «پنل من» and «بازگشت به سایت»), accent-bar active state and a footer chip with the administrator and a sign-out button. Styles live in `assets/admin.css`; `.dash-sidebar` (FEAT-022) is unchanged. 3 new Vitest tests (96 total). |

| 2026-11-28 | FEAT-025: typed `api/client.ts` (bearer token, Persian errors, offline catalog fallback), `api/auth|catalog|account`, API-backed session store with `restore()`, `/dashboard` and `/read/:id` route guard, and the header account menu. ADR-0013 records the decisions; the frontend suite is now 84 tests. |

| 2026-11-29 | FEAT-026: role-aware landing (readers in `/dashboard`, admins in `/admin`), a shared dark `PanelShell` used by both dashboards, and 50 Ketabrah titles (`kb01`–`kb50`) seeded beside the 12 classics; the home page caps curated rows and adds a full-catalog grid. |

| 2026-11-29 | FEAT-026: every cover now paints original abstract artwork per subject (`frontend/src/assets/covers/`), generated for this project behind the typographic title and a dark readability gradient; no external cover files are copied. |

| 2026-11-29 | FEAT-027: roles, permissions, `role_permissions`, `user_roles` and `audit_logs` tables; the permission catalog lives in `app/core/permissions.py` and is mirrored on seed. Every admin endpoint is guarded by `require_permission`, the console gains «نقش‌ها و مجوزها» and «تاریخچهٔ فعالیت», users can hold several roles, and the last active super administrator cannot be demoted. 13 new pytest tests (77 total) and 4 new Vitest tests (113 total). |

| 2026-11-29 | FEAT-027 docs: `docs/dashboard-specification.md`, `docs/user-journey.md`, `docs/role-permission-matrix.md`, `DATABASE-DESIGN.md` and `docs/test-plan.md` describe roles, menus, page states, journeys (Mermaid), the 13-table schema with ERD and the test scenarios; ADR-0015 records the RBAC decision. |

Last updated: 2026-11-29
