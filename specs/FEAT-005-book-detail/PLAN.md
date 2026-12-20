# PLAN.md — FEAT-005: Book Detail Page

Project: Digital Library Platform (کتابخانه دیجیتال)
Scope: Frontend only (`D:\ES-project\frontend`)
Status: Approved (Gate 3, 2026-11-24)
Upstream: `specs/FEAT-005-book-detail/SPEC.md`

---

## 1. Backend Design

**None.** Detail data and reviews are local modules. `GET /api/v1/books/{id}`
(FEAT-006) must return the same field names as the `Book` type; the reviews
shape is the contract FEAT-011 will extend.

---

## 2. Frontend Design

### 2.1 Files

```
frontend/src/
├── data/books.ts          Book gains translator?, description, toc, sample,
│                          rating, ratingCount; all 12 records filled
├── data/reviews.ts        Review type, mock reviews, reviewsFor(bookId)
├── views/BookDetailView.vue   replaces the FEAT-005 stub
└── assets/main.css        detail layout, breadcrumb, stars, reviews, sample
tests/unit/BookDetailView.spec.ts
```

### 2.2 Data model delta

```ts
interface Book {
  // existing: id, title, author, publisher, category, kind, price,
  //           discountPercent?, isNew?, isBestseller?, isSpecialOffer?
  translator?: string      // absent for Persian-authored works
  description: string
  toc: string[]
  sample: string
  rating: number           // 0–5, one decimal
  ratingCount: number
}

interface Review {
  id: string
  bookId: string
  author: string
  rating: number
  text: string
  date: string             // display string, Jalali «۱۴۰۵/۰۸/۱۲»
}
```

The eight FEAT-005 fields are **required** on `Book` (except `translator`) so
no view needs fallbacks. The `BookCard.spec.ts` fixture is updated in the same
commit; `searchBooks` keeps ignoring the new fields (search stays on
title/author/publisher per FEAT-004).

### 2.3 View structure

| Block | Element | Notes |
|---|---|---|
| Breadcrumb | `<nav aria-label="مسیر صفحه">` | house → `/`, category → `/search?category=…`, current title plain text |
| Header block | `<article class="book-detail">` | cover placeholder (aria-hidden) + info column |
| Info | `<h1>`, author, translator?, publisher, rating, price box | stars `aria-hidden`, rating text accessible |
| Actions | RouterLink `/login` + `<button aria-expanded>` | sample panel is inline, not a modal |
| Content | three `<section>`s | معرفی / فهرست مطالب (`<ol>`) / نظرات (`<ul>`) |
| Not found | `<main>` with `<h1>کتاب پیدا نشد.</h1>` | same route, unknown id |

`book` is a `computed` over `route.params.id`, so client-side navigation
between two books re-renders correctly.

### 2.4 Styling

New token-only rules: `.detail-page`, `.breadcrumb`, `.book-detail`,
`.detail-cover`, `.detail-info`, `.detail-author`, `.detail-meta`,
`.detail-rating`, `.stars`, `.rating-count`, `.detail-price`,
`.detail-actions`, `.sample-panel`, `.detail-section`, `.review-list`,
`.review`, `.review-head`, `.review-author`, `.review-rating`, `.review-date`.

Layout: `grid-template-columns: minmax(12rem, 16rem) 1fr` on `≥ 640px`,
single column below. Cover uses the same gradient placeholder as `BookCard`.

### 2.5 Routing

`/books/:id` already exists (FEAT-003) and lazy-loads `BookDetailView`; only
the component body changes.

---

## 3. Test Plan (TDD — written before the view)

`tests/unit/BookDetailView.spec.ts` (router mocked: `useRoute().params.id` and
`useRouter()`; `RouterLink` stubbed for href assertions):
1. `b1` → `<h1>صد سال تنهایی</h1>`, author, publisher, translator «بهمن فرزانه»،
   rating «۴٫۶ از ۵» and «(۴۱۲ امتیاز)».
2. `b1` → discounted price «۱۵۱٬۰۰۰ تومان» plus the struck-through
   «۱۸۹٬۰۰۰ تومان».
3. `b9` (free) → «رایگان».
4. breadcrumb category link «رمان» → `/search`.
5. sample toggle: heading «نمونه کتاب» absent, click «نمونه» → present,
   `aria-expanded="true"`.
6. `b1` → both mock reviews render; `b7` → the empty message.
7. `zzz` → `<h1>کتاب پیدا نشد.</h1>` and a link back to `/`.
8. «ورود برای خرید» links to `/login`.

### Red → Green → Refactor
1. Extend the data modules and write the spec (Red).
2. Implement `BookDetailView.vue` + CSS (Green).
3. Refactor; update `Task-List.md`, `AGENTS.md`.

---

## 4. Migration / Deployment Notes

- `Book` gains required fields; all mock records are updated in the same
  change, and no persisted data exists.
- `BookCard.spec.ts` fixture gains the new fields (type-level only).
- No route, port or build change.

---

## 5. Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | Required fields break existing fixtures | Typecheck catches it; fix in the same commit |
| 2 | Two `<h1>` when a page embeds the detail | Detail owns the only `<h1>`; header uses links |
| 3 | Persian decimal separator differs across ICU | Asserted once against the helper; other tests use semantic queries |
| 4 | Long descriptions break the two-column grid | `minmax()` columns + `min-width: 0` on the info column |
| 5 | Sample panel is mistaken for the reader | Copy says «نمونه کتاب» and FEAT-018 owns reading |

---

## 6. Approval Gates

- **Gate 4 (ADR):** not required — no new dependency, route or pattern.
- **Gate 5 (Implementation):** executed 2026-11-24, tests first.
