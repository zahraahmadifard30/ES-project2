# PLAN.md — FEAT-021: Site-wide Light/Dark Theme Toggle

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`)
Status: Approved (Gate 3, 2026-11-24)
Upstream: `specs/FEAT-021-theme-toggle/SPEC.md`

---

## 1. Backend Design

**None.** The preference stays in `localStorage["theme"]` exactly as FEAT-020
decided; changing that to a server profile is FEAT-001 work.

---

## 2. Frontend Design

### 2.1 Files

```
frontend/src/
├── components/ui/ThemeToggle.vue      new: one button, owns useTheme()
├── components/layout/AppHeader.vue    add <ThemeToggle /> next to «ورود»
├── components/layout/AuthShell.vue    replace inline button with
│                                      <ThemeToggle floating />
└── assets/main.css                    split .theme-btn (base) from
                                       .theme-btn.floating (auth placement)
tests/unit/ThemeToggle.spec.ts         new
```

### 2.2 Component contract

```vue
<ThemeToggle floating? />
```

- `useTheme()` inside the component: `isDark` drives the icon and `toggle`
  flips the class + storage.
- `floating` prop only adds the absolute top-left placement used by
  `AuthShell`; the header uses the default inline placement.
- Accessible name is constant («تغییر تم»); icons are decorative.

### 2.3 Why a component instead of copy-paste

The sun/moon SVGs and the button markup were inline in `AuthShell`. A single
component keeps one source of truth for the label, the icons and the toggle
behaviour, and lets the header reuse it without duplicating markup. `AuthShell`
keeps its props, slots and behaviour, so the FEAT-020 acceptance criteria are
unaffected.

### 2.4 Known limitation

Each mounted toggle owns its own `isDark` ref, initialised from
`localStorage`. Two toggles are never mounted at the same time (auth shell vs.
public header), and every route change re-reads storage, so the modes always
agree (SPEC AC-04). If a future layout mounts two toggles simultaneously,
`useTheme` must be promoted to a shared store.

---

## 3. Test Plan (TDD — written before the component)

`tests/unit/ThemeToggle.spec.ts`:
1. light start → click adds `dark` to `<html>` and stores `"dark"`; second
   click removes it and stores `"light"`.
2. stored `"dark"` → initial render already has the `dark` class.
3. the button exposes the accessible name «تغییر تم» in both states.

`HomeView.spec.ts` keeps passing because the new button needs no router
context; `LoginView.spec.ts` keeps passing because `AuthShell` behaviour is
unchanged.

---

## 4. Migration / Deployment Notes

- No data or routing change.
- `AuthShell` markup is reduced; its CSS placement moves to
  `.theme-btn.floating` with identical values.
- Dev server and production build are unchanged.

---

## 5. Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | Two `useTheme` instances drift apart | They never coexist; each reads storage at mount (documented limitation) |
| 2 | Header height jumps when toggling | Icons are the same size and the button padding is fixed |
| 3 | Refactor breaks the login page | AuthShell keeps props/slots; `LoginView` tests re-run |

---

## 6. Approval Gates

- **Gate 4 (ADR):** not required — reuses the FEAT-020 decision (localStorage +
  `dark` class) and adds no dependency.
- **Gate 5 (Implementation):** executed 2026-11-24, tests first.
