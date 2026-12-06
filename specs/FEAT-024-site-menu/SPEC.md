# SPEC.md — FEAT-024: Site Navigation Menu

## Status
Approved

## User Story
As a visitor, I want a visible menu on every public page, so that I can reach the
catalog, the categories, the dashboard and the information pages in one click.

## Acceptance Criteria
1. AC-1: The public header contains a `nav` labelled «منوی اصلی» with links to
   خانه, درباره ما and ارتباط با ما.
2. AC-2: The header has a «دسته‌بندی‌ها» button that toggles a category panel with
   `aria-expanded` and `aria-controls`; the panel lists all five catalog
   categories plus «همه کتاب‌ها», each linking to `/search` with the right query.
3. AC-3: Choosing a category closes the panel.
4. AC-4: The header offers «پنل من» (`/dashboard`) next to the existing «ورود»
   link, and the theme toggle stays in place.
5. AC-5: The footer becomes a three-column sitemap: brand and description, quick
   links (خانه، جست‌وجو، کتابخانه من، درباره ما، ارتباط با ما) and contact
   details, with a copyright line.
6. AC-6: Header and footer menus appear on the home, search, detail, about,
   contact and dashboard pages through the shared components.
7. AC-7: Menu states and panels use only theme tokens and stay legible in both
   light and dark themes; the header keeps wrapping on narrow screens.

## Out of Scope
- A hamburger drawer for mobile (the menu wraps instead).
- Mega-menu artwork, badges or per-user menus.
- Admin navigation.

## Non-Functional Requirements
- Keyboard operable: the category button is a real `<button>`, links are anchors.
- No production dependency added.

## Open Questions
- Should the category panel open on hover? Kept click-only for touch and keyboard
  predictability.
