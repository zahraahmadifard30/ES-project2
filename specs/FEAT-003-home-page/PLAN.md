# PLAN.md — FEAT-003: Home Page & Curated Sections

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`)
Status: Approved (Gate 3, 2026-11-24)
Upstream: `specs/FEAT-003-home-page/SPEC.md`

---

## 1. Backend Design

**None.** No endpoint, no database change. The catalog is a typed local module
(`src/data/books.ts`) so the page is demoable and testable before FEAT-006 ships.
Replacing it with `GET /api/v1/books?section=...` is FEAT-004/FEAT-006 work and
must keep the `Book` interface as the boundary type.

---

## 2. Frontend Design

### 2.1 Files

```
frontend/src/
├── data/books.ts                 Book type + 12 mock books + homeSections
├── utils/format.ts               formatNumber / formatPrice / finalPrice (Intl fa-IR)
├── components/
│   ├── book/BookCard.vue         one card (cover placeholder, kind, discount, price)
│   ├── book/BookSection.vue      <section> + <h2> + grid of BookCard
│   └── layout/
│       ├── AppHeader.vue         brand + «ورود» link
│       └── AppFooter.vue         one-line footer
└── views/
    ├── HomeView.vue              header + hero + four sections + footer
    └── BookDetailView.vue        FEAT-005 stub (shows the route id)
tests/unit/
├── HomeView.spec.ts
├── BookCard.spec.ts
└── format.spec.ts
```

### 2.2 Data model (`src/data/books.ts`)

```ts
type BookKind = 'text' | 'audio'
interface Book {
  id: string
  title: string
  author: string
  category: 'رمان' | 'روانشناسی' | 'علمی' | 'کودک' | 'مجلات'
  kind: BookKind
  price: number                 // Toman, original price
  discountPercent?: number
  isNew?: boolean
  isBestseller?: boolean
  isSpecialOffer?: boolean
}
```

`homeSections` derives the four sections from those flags, so the view never
hard-codes book lists (SPEC AC-06). Prices are integers (SAD §7 money rule).

### 2.3 Price formatting (`src/utils/format.ts`)

- `formatNumber(n)` → `Intl.NumberFormat('fa-IR')`.
- `finalPrice(book)` → `round(price × (100 − discount) / 100, 1000)`; never NaN,
  never floating point in the displayed value.
- `formatPrice(n)` → `«رایگان»` for 0, otherwise `«<fa digits> تومان»`.

### 2.4 Components

| Component | Props | Notes |
|---|---|---|
| `BookCard.vue` | `book: Book` | `RouterLink` root, `<h3>`, kind badge, discount badge, struck-through original price, `aria-hidden` cover |
| `BookSection.vue` | `title: string`, `books: Book[]` | `<section>` + `<h2>`; renders nothing when `books` is empty |
| `AppHeader.vue` | — | `<header>`, brand link `/`, «ورود» link `/login` |
| `AppFooter.vue` | — | `<footer>` with the platform name |
| `HomeView.vue` | — | `<h1>` hero, `v-for` over `homeSections` |
| `BookDetailView.vue` | — | stub: title from `route.params.id`, link back to `/` |

### 2.5 Routing change

| Path | Before (FEAT-020) | After (FEAT-003) |
|---|---|---|
| `/` | redirect → `/login` | `HomeView` |
| `/login` | `LoginView` | unchanged |
| `/register` | stub | unchanged |
| `/library` | stub | unchanged |
| `/books/:id` | — | `BookDetailView` (FEAT-005 stub) |

The FEAT-020 PLAN §3.3 redirect was a placeholder for its own slice; this
feature makes `/` the public landing page. FEAT-020's acceptance criteria do not
depend on that redirect.

### 2.6 Styling

New rules appended to `src/assets/main.css`, all using the existing tokens:
`.app-header`, `.app-shell`, `.home`, `.hero`, `.home-section`, `.book-grid`,
`.book-card`, `.book-cover`, `.book-initial`, `.book-kind`, `.book-off`,
`.book-title`, `.book-author`, `.book-price`, `.price-old`, `.free`,
`.app-footer`. The `--success` / `--success-soft` tokens are added (values from
the reference design tokens) for the «رایگان» label.

Grid: `repeat(auto-fill, minmax(10rem, 1fr))`, so 360 px yields two columns and
no horizontal scroll.

---

## 3. Test Plan (TDD — written before components)

Runner: Vitest + `@testing-library/vue` + jsdom, `RouterLink` stubbed for href
assertions (same helper approach as `LoginView.spec.ts`).

### 3.1 `format.spec.ts`
1. `formatNumber(1200)` → Persian digits with the `٬` separator.
2. `formatPrice(0)` → «رایگان».
3. `formatPrice(45000)` → «۴۵٬۰۰۰ تومان».
4. `finalPrice` applies the discount and rounds to 1000 Toman; no discount
   returns the original price.

### 3.2 `BookCard.spec.ts`
1. renders title, author, «متنی» badge and a Toman price; root link href is
   `/books/{id}`.
2. audio book shows «صوتی».
3. discounted book shows «۲۰٪ تخفیف» and a struck-through original price.
4. free book shows «رایگان» and no Toman amount.

### 3.3 `HomeView.spec.ts`
1. renders `<h1>` with «کتابخانه دیجیتال», the brand link and the «ورود» link
   to `/login`.
2. renders the four section headings in order (AC-02).
3. a book flagged `isNew` appears inside the «تازه‌ها» section only; a
   discounted book appears in «تخفیف‌دار».
4. no section renders an empty grid; every card is a link (AC-05).

### 3.4 Red → Green → Refactor
1. Write the three spec files (Red: modules missing).
2. Add `data/books.ts` + `utils/format.ts` (Green for 3.1).
3. Add `BookCard.vue`, `BookSection.vue`, header/footer, `HomeView.vue`,
   `BookDetailView.vue`, router and CSS (Green for 3.2/3.3).
4. Refactor, flip `Task-List.md` FEAT-003 cells.

---

## 4. Migration / Deployment Notes

- No data migration; mock module only.
- `/` changes from redirect to a real view — no bookmark breakage.
- Production build unchanged (static Vite output served by Nginx, SAD §10.2).
- Dev server remains `127.0.0.1:5174`.

---

## 5. Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | Persian digit/separator assertions are brittle across ICU versions | Assert through the tested helper once, then use semantic text queries elsewhere |
| 2 | Mock data could drift into "fake backend" | `Book` is a boundary type; FEAT-006 replaces only `data/books.ts` |
| 3 | Grid overflow at 360 px | `auto-fill` + `minmax(10rem, 1fr)`, no fixed widths |
| 4 | Duplicate `<h1>` with login page | Home renders exactly one `<h1>`; test asserts `level: 1` |
| 5 | Theme drift | Only tokens, no hex values in components |

---

## 6. Revision 2 — Visual Upgrade (2026-11-28)

The landing experience is still `/` (home). The browser tab title in
`index.html` changes from «ورود به حساب» to «خانه — کتابخانه دیجیتال» so the
first page a visitor opens is labelled as the home page.

- `components/book/BookCover.vue` (new): generated cover from the book's
  subject palette (five deep gradients), a spine, a glow and one of three
deterministic patterns chosen by the book id, plus category/title/author. It is
  `aria-hidden` because the same text is already in the card/detail markup.
- `BookCard.vue` and `BookDetailContent.vue` use it instead of the letter
  placeholder; the detail page passes `large`.
- `HomeView.vue`: hero with eyebrow, «خانهٔ کتابخانه دیجیتال» `h1`, lead text,
  two calls to action and three catalog counters, beside a generated
  illustration (`assets/hero-library.jpg`, imported through Vite).
- CSS moves to `assets/pages.css` and is imported **after** `main.css` in
  `main.ts`, so page-level overrides win without `!important`.
- Test update: cover text duplicates the card title/author, so those
  assertions use `getAllByText`; new `BookCover.spec.ts` covers palette,
  stability and the large variant.

## 7. Approval Gates

- **Gate 4 (ADR):** not required — no new technology, pattern or dependency;
  reuses ADR-0011 toolchain and FEAT-020 design tokens.
- **Gate 5 (Implementation):** approved 2026-11-24, TDD order as in §3.4.
