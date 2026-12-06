# SPEC.md — FEAT-026: Home Panel, Split Dashboards & Ketabrah Catalog

## Status

Done (revision 1, 2026-11-29)

## User Story

As a signed-in reader, I want to land in my own home panel right after signing in, with a
menu that matches my role, so that I never see the administrator console (or the marketing
page) unless it belongs to me. As a visitor, I want the catalog to look like a real Persian
bookstore, filled with recognisable titles rather than a dozen placeholders.

## Acceptance Criteria

1. AC-1: After a successful sign-in without a `redirect` query, a reader lands on the user
   panel (`/dashboard`) and an administrator lands on the admin console (`/admin`).
2. AC-2: While authenticated, visiting `/` opens the panel for that role instead of the
   public landing page; guests still see the public landing page at `/`.
3. AC-3: The user panel uses the same dark side panel as the admin console: brand header,
   grouped menu, numeric badges, an accent-bar active item, a user chip and a sign-out
   button.
4. AC-4: The two panels are separate surfaces: distinct page headings, distinct menu
   labels/groups and distinct routes. The user panel never calls admin endpoints.
5. AC-5: The seeded catalog contains exactly 50 additional Ketabrah titles (`kb01`–`kb50`)
   beside the 12 demo classics, with title, author, category, price, discount, description
   and a generated text edition so every card can be opened and read.
6. AC-6: The home page shows the four curated sections with at most 8 cards each plus a
   full-catalog grid, and its counters reflect the live API totals.
7. AC-7: `/admin` still requires the admin role on the client and the server (ADR-0014).

## Out of Scope

- Scraping or storing Ketabrah cover images, descriptions or any copyrighted text; only
  bibliographic facts (title, author, list price) are used and covers stay procedural.
- Importing real Ketabrah accounts, reviews or reading licences.
- Publisher role dashboards, recommendations, or per-section admin curation.
- Refresh tokens, rate limiting and other deferred auth work.

## Non-Functional Requirements

- No horizontal overflow of the panel between 360px and 1440px; the panel is sticky on
  desktop and stacks above the content below 900px.
- All new UI copy is Persian and RTL; numbers use Persian digits via `formatNumber`.
- Catalog additions must not add a runtime dependency or a network call to Ketabrah.
- The seed stays idempotent: restarting the API adds no duplicates.

## Open Questions

- Should the 50 imported titles later be replaceable by a real publisher feed? (FEAT-007)
