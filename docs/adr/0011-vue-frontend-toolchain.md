# ADR-0011: Build the Vue 3 Frontend on Vite and Bundle Vazirmatn

## Status

Accepted

## Context

FEAT-020 introduces the first frontend code in the repository: a Persian,
RTL login page. AGENTS.md §1 already mandates Vue.js 3 (Composition API,
`script setup`), Vue Router, Pinia and Vitest, but it does not say which build
tool, type-checker or test helper library to use, and the page must render
Persian text with the Vazirmatn typeface.

Two constraints shaped the decision:

1. The login page must be identical to the reference design in
   `D:\auction-shop-dev` (React 19 + Tailwind 4), which bundles Vazirmatn from
   the npm package `vazirmatn@^33`.
2. AGENTS.md §5 forbids adding a production dependency without an ADR.

## Options Considered

1. **Vite + Vitest + `@testing-library/vue`** — the stack the Vue ecosystem
   targets; instant dev server, native ESM, one config file shared by
   dev/build/test; `@testing-library/vue` is what AGENTS.md §4.3 requires.
   Pros: minimal configuration, fast, no legacy webpack plugins.
   Cons: one more toolchain to keep updated.
2. **Vue CLI (webpack)** — Pros: historically familiar. Cons: maintenance
   mode, slow builds, Jest-based testing that duplicates Vitest.
3. **Vazirmatn from a CDN** — Pros: no dependency. Cons: network required on
   every page load, breaks offline development and the no-network NFR, and
   adds a third-party origin to the CSP later.
4. **System font fallback only** — Pros: zero dependencies. Cons: Persian
   glyph metrics differ from the reference; visual parity is lost.

## Decision

We chose **Vite 8 + Vitest 5 + `@testing-library/vue` + TypeScript strict**, and
we bundle **`vazirmatn` (^33.0.3)** from npm into the app CSS. All of these are
frontend tooling for the stack already accepted in ADR-0001; `vazirmatn` is a
font asset, not a runtime library, and it is loaded locally with no network
call. No Tailwind or component library is added: the design tokens from the
reference `index.css` are hand-written in `frontend/src/assets/main.css`.

## Consequences

- Positive: one toolchain for dev, build and tests; Persian text renders
  exactly like the reference; no CDN dependency; tests use the semantic
  `render`/`getByRole` style required by AGENTS.md §4.3.
- Negative: `frontend/node_modules` and `dist/` grow (already git-ignored);
  the font adds ~450 KB of woff2 files to the production build.
- Neutral: the dev server is pinned to `127.0.0.1:5174` because 5173 hosts the
  static reference demo; production still serves the static build via Nginx
  (SAD §10.2).

## References

- AGENTS.md §1 (stack), §4.3 (frontend testing rules), §5 (dependency + ADR)
- `specs/FEAT-020-login-page/SPEC.md`, `specs/FEAT-020-login-page/PLAN.md`
- ADR-0001-use-vue-fastapi-tdd.md
- Reference design (read-only): `D:\auction-shop-dev\auction-shop-dev\client`
