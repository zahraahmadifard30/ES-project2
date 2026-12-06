# SPEC.md — FEAT-018: Reading Experience (text only)

## User Story

As a reader who owns a book,
I want a comfortable reading page with typography controls and saved progress,
so that I can read on the site and pick up where I stopped.

## Acceptance Criteria

1. AC-1: `/read/:id` is available only to a signed-in user (guest → `/login?redirect=…`).
2. AC-2: The page renders the book title and every paragraph of its text.
3. AC-3: The reader offers three font sizes (16/19/22 px) with `aria-pressed`, and a
   line-height slider that applies immediately.
4. AC-4: A progress slider and a «ذخیرهٔ پیشرفت» button persist 0–100 through
   `PUT /me/library/{id}/progress`, with a Persian success/failure notice.
5. AC-5: Leaving the page saves the progress silently when it changed.
6. AC-6: A paid book that is not owned shows «امکان خواندن این کتاب نیست.» with the API
   reason and a way back to the library.
7. AC-7: The dashboard book list links each item to the reader.

## Out of Scope

- Audio playback (ADR-0012: text-only catalog).
- Pagination or chapter navigation, bookmarks, annotations, highlighting.
- Automatic scroll tracking and per-device sync beyond the single progress column.
- DRM for EPUB/PDF files (REQ out of scope v1).

## Non-Functional Requirements

- The reader is RTL, justified, with a maximum line width for readability.
- No layout shift: the toolbar keeps its height across font changes.
- The content request is denied with 403 for unowned paid books (server-enforced).

## Open Questions

- Should progress be computed from scroll position automatically, and saved with
  throttling (FEAT-019)? Decide before adding chapter pagination.

Last updated: 2026-11-28
