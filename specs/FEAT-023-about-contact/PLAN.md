# PLAN.md — FEAT-023: About & Contact Pages

## Backend Design
None. The contact form is a local mock: it validates, shows a notice and resets.
`POST /contact` is deliberately not invented; the ticket API belongs to a future
feature with its own SPEC.

## Frontend Design
- `views/AboutView.vue`: hero, story section, three value cards, a four-cell
  statistics strip, and two calls to action (`/contact`, `/search`).
- `views/ContactView.vue`: `values`/`touched`/`submitted` reactive state like
  `LoginView`; fields use `FormField` except the message, which is a labelled
  `<textarea class="input textarea">`; errors come from
  `utils/validation.ts` (`validateName`, `validateEmail`, `validateSubject`,
  `validateMessage`).
- `utils/validation.ts`: add the three contact validators next to the existing
  ones; empty string still means valid.
- `router`: add `/about` and `/contact` as lazy routes.
- Styles: `.info-page`, `.info-hero`, `.info-card`, `.stat-strip`,
  `.contact-grid`, `.contact-form`, `.channel` in `assets/pages.css`.

## Test Plan (TDD)
`tests/unit/AboutView.spec.ts` (Red first):
1. One `h1` «درباره ما» and the three section headings.
2. The statistics strip lists four numbers.
3. A `/contact` call to action exists.

`tests/unit/ContactView.spec.ts` (Red first):
1. Renders the form and all four support channels.
2. Empty submit shows the three required errors and no notice.
3. A five-character message shows the length error.
4. A valid submit shows the status notice and clears the name field.

## Migration/Deployment Notes
None.

## Risks & Mitigations
- Duplicate link names in header/footer → tests use `getAllByRole` or scope to
  `main`.
- Textarea reusing `.input` keeps focus/error styling consistent with `FormField`.
