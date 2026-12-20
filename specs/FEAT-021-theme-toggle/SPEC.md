# SPEC.md — FEAT-021: Site-wide Light/Dark Theme Toggle

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`)
Status: Approved — Gates 2/3 complete (2026-11-24)
Related: FEAT-020 AC-08 (theme behaviour on the auth shell), ADR-0011 (stack)

---

## User Story

As a visitor, I want to switch the whole site between light and dark mode from
any page, so that I can read comfortably in my preferred appearance.

---

## Acceptance Criteria

1. **AC-01 (Coverage):** `.theme-btn` appears in the public header on every
   public page (home, search, book detail) and stays on the auth shell
   (login/register) in its floating top-left position.
2. **AC-02 (Toggle):** Clicking the button toggles the `dark` class on
   `<html>` and writes `localStorage["theme"] = "dark" | "light"`.
3. **AC-03 (Persistence):** A reload restores the stored choice; with no stored
   value the initial theme follows `prefers-color-scheme: dark`.
4. **AC-04 (Consistency):** The same choice applies to every page reached
   without a reload (client-side navigation), because each toggle initialises
   from the stored value.
5. **AC-05 (A11y):** The control is a `<button type="button">` with the
   accessible name «تغییر تم», keyboard operable, with the shared
   `:focus-visible` ring; the sun/moon icons are `aria-hidden` so the name does
   not change with the theme.
6. **AC-06 (Both modes styled):** Header, cards, filters, forms, errors,
   notices and the empty state use design tokens only, so both modes keep
   readable contrast; no hard-coded colours are introduced.

---

## Out of Scope

- Per-user server-side preference (needs FEAT-001 + profile API).
- Automatic day/night scheduling or following a system change at runtime.
- Pre-paint inline script to avoid the first-frame flash (no SSR in v1).
- A theme switch on the 404/stub pages that do not use the shared shell.

---

## Non-Functional Requirements

- **No new dependency**; reuses `useTheme` and the FEAT-020 tokens.
- **No layout shift:** the button has a fixed 2rem hit area class and the header
  keeps its height in both modes.
- **Testability:** toggle behaviour covered by a Vitest component test.

---

## Open Questions

None.

---

## References

- `srs.md` (software requirements; no contradiction)
- `specs/FEAT-020-login-page/SPEC.md` AC-08
- `frontend/src/composables/useTheme.ts`, `frontend/src/assets/main.css`
