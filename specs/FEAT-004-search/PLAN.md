# PLAN.md — FEAT-004: Book Search & Filtering

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`)
Status: Approved (Gate 3, 2026-11-24)
Upstream: `specs/FEAT-004-search/SPEC.md`

---

## 1. Backend Design

**None.** Search is a pure function over the local catalog. FEAT-006 replaces
the data source and, per ADR-0006/SAD §4.3, must hide engine differences behind
a repository; the `SearchFilters` object is the contract the API will accept.

---

## 2. Frontend Design

### 2.1 Files

```
frontend/src/
├── utils/search.ts               normalizeText, searchBooks, filter types
├── components/search/SearchBox.vue   header form → /search?q=
├── components/layout/AppHeader.vue   hosts SearchBox (modified)
├── views/SearchView.vue          filters + results + empty state
├── router/index.ts               add /search (modified)
├── data/books.ts                 add `publisher` to Book (modified)
└── assets/main.css               search box + filters styles (modified)
tests/unit/
├── search.spec.ts                pure matching/filter rules
├── SearchBox.spec.ts             submit → router.push
└── SearchView.spec.ts            results, count, empty state, URL updates
```

### 2.2 `src/utils/search.ts`

```ts
type KindFilter = 'all' | 'text' | 'audio'
type PriceFilter = 'all' | 'free' | 'paid'
type CategoryFilter = 'all' | CategoryName

interface SearchFilters {
  query?: string
  kind?: KindFilter
  price?: PriceFilter
  category?: CategoryFilter
}

normalizeText(value: string): string
// strips harakat and ZWNJ/bidi marks, folds ي→ی، ك→ک، ة/ۀ→ه، أ/إ/آ→ا،
// collapses whitespace, trims, lowercases (Latin only)

searchBooks(books: Book[], filters?: SearchFilters): Book[]
// 1. filter kind, category, price (price 0 = free)
// 2. tokenise the normalized query; every token must appear in the
//    normalized `${title} ${author} ${publisher}`
```

Order: text matching is AND across tokens and OR across fields.

### 2.3 `SearchBox.vue`

- `role="search"` form, `type="search"` input (accessible role `searchbox`),
  label «جستجوی کتاب», placeholder «نام کتاب، نویسنده یا ناشر».
- Local ref initialised from `route.query.q`, kept in sync with a `watch`.
- Submit → `router.push({ path: '/search', query: { q } })`, or `{ path: '/search' }`
  when the input is empty/whitespace.

### 2.4 `SearchView.vue`

- Reads `q`, `kind`, `price`, `category` from `route.query` (computeds), so the
  URL is the single source of truth (`replace` on change).
- `setFilter(key, value)` clones the current query, removes the key for `all`,
  and calls `router.replace({ path: '/search', query })`.
- Renders `<h1>جستجوی کتاب</h1>`, three labelled `<select>` filters, an
  `aria-live="polite"` count «<n> کتاب یافت شد», the `BookCard` grid, or the
  empty message.

### 2.5 Routing

| Path | Component | Notes |
|---|---|---|
| `/search` | `SearchView` | lazy-loaded like the other secondary routes |

`/` (home) and `/books/:id` are unchanged; the header gains the search form on
both pages because it lives in `AppHeader`.

### 2.6 Styling

New rules next to the header block: `.search-box`, `.search-input`,
`.search-submit`, `.filters`, `.filter`, `.result-count`, `.empty-state`.
Header becomes `flex-wrap` so the form wraps under the brand on narrow screens;
`min-width: 0` on the form keeps it from overflowing at 360 px.

---

## 3. Test Plan (TDD — written before implementation)

### 3.1 `search.spec.ts` (pure)
1. empty filters return the whole catalog;
2. matches title, author and publisher;
3. multi-token AND: `گابریل مارکز` matches, `گابریل ناموجود` does not;
4. letter normalization: `كيمياگر` matches «کیمیاگر»;
5. ZWNJ equivalence: `پرفروشها`/`پرفروش‌ها` (asserted through a title search);
6. `kind` filter (`audio` → the single audio book);
7. `price` filter (`free` → only the 0-Toman book, `paid` → the other 11);
8. `category` filter (`علمی` → two books);
9. combined query + kind + price narrows to one book.

### 3.2 `SearchBox.spec.ts`
1. typing and submitting pushes `{ path: '/search', query: { q } }`;
2. empty submit pushes `{ path: '/search' }`;
3. the input is prefilled from `?q=`.

### 3.3 `SearchView.spec.ts`
1. no query → 12 book links and the count «۱۲ کتاب یافت شد»;
2. `q=کیمیاگر` → only `/books/b3`;
3. `q=ناموجود` → empty message and no cards;
4. changing the type filter calls `router.replace` with `{ kind: 'audio' }`
   merged into the existing query and drops `all` values;
5. `kind=audio` in the URL renders only the audio book.

### 3.4 Red → Green → Refactor
1. Write the three spec files (Red).
2. Add `publisher` + `utils/search.ts` (Green for 3.1).
3. Add `SearchBox`, `SearchView`, header/router/CSS wiring (Green for 3.2/3.3).
4. Refactor; update `Task-List.md` and `AGENTS.md` tree.

---

## 4. Migration / Deployment Notes

- `Book` gains a required `publisher` field; all 12 mock records are updated in
  the same commit. No persisted data exists yet, so no migration.
- Existing `HomeView` tests stub the new `SearchBox` (it needs router context).
- Dev server and production build are unchanged.

---

## 5. Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | ZWNJ/letter variants cause invisible duplicate results | Central `normalizeText` used by both index and query; unit tests pin the cases |
| 2 | URL and UI drift apart | URL is the only state; controls derive from `route.query` |
| 3 | Header form breaks on 360 px | `flex-wrap` + `min-width: 0` + shrinking input |
| 4 | `useRoute` in `AppHeader` breaks router-less component tests | `HomeView.spec` stubs `SearchBox`; dedicated specs mock `vue-router` |
| 5 | Search scope creeping into detail fields | SPEC Out of Scope lists translator/ISBN/description |

---

## 6. Approval Gates

- **Gate 4 (ADR):** not required — no new dependency or pattern; a pure
  function plus a view on the existing stack.
- **Gate 5 (Implementation):** approved and executed 2026-11-24 in the order of
  §3.4.
