# گزارش تحویل تمرین ۲ — کتابخانه دیجیتال

این فایل همهٔ مستندات تمرین «تحلیل، طراحی، پیاده‌سازی داشبوردها و طراحی پایگاه داده با کمک هوش مصنوعی» را در یک جا جمع می‌کند.



- مخزن: https://github.com/zahraahmadifard30/ES-project2

- شاخه‌ها: `main` و `feature/zahraahmadifard_hw2`

- کامیت: `64ef654`

- پشته: Vue 3 + Vite + Pinia (فرانت)، FastAPI + SQLAlchemy 2 (بک‌اند)، SQLite/PostgreSQL

- تست‌ها: ۷۷ تست بک‌اند (pytest)، ۱۱۳ تست فرانت (Vitest)، ۱۵ تست End-to-End (Playwright)



## فهرست مستندات

- [README](#readme)

- [مشخصات داشبوردها](#dashboard-specification)

- [سفر کاربر](#user-journey)

- [طراحی پایگاه داده](#database-design)

- [ماتریس نقش و مجوز](#role-permission-matrix)

- [نقشه تست](#test-plan)

- [معماری نرم‌افزار](#sad)

- [لیست کارها](#task-list)

- [ردیابی نیازمندی‌ها](#requirements-trace)

- [راهنمای عامل‌ها](#agents)



---

<a id="README"></a>

# README

> منبع: `README.md`

# ES-project — Digital Library Platform

A professional digital library management platform (Vue 3 + FastAPI + SQLite/PostgreSQL).

Stack: Vue.js 3 (Composition API) + Vue Router + Pinia + Vitest · FastAPI +
SQLAlchemy 2.0 async + Pydantic v2 + pytest
Methodology: TDD + Spec-Driven Development

## Quick start

### 1. API (port 8000)

```bash
cd backend
py -m pip install -e ".[dev]"          # first time only
py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- Readiness: <http://127.0.0.1:8000/health/ready>
- Interactive docs: <http://127.0.0.1:8000/docs>
- The database (`backend/dev.db`, SQLite) is created and seeded on first start.
- Demo account: `sara@example.com` / `password123` (wallet 320,000 Toman, three books,
  three favorites).
- Demo admin: `admin@example.com` / `admin12345` — the admin console is at
  <http://127.0.0.1:5174/admin> (FEAT-006 + FEAT-012).

### 2. Frontend (port 5174)

```bash
cd frontend
npm install                            # first time only
npm run dev                            # http://127.0.0.1:5174
```

The client reads the API base URL from `VITE_API_URL` (default `http://127.0.0.1:8000`).
If the API is not running, the home/search/detail pages still render the bundled catalog;
sign-in, the dashboard, purchases and the reader need the API.

## Checks

| What | Command |
|------|---------|
| Backend tests | `cd backend && py -m pytest -q` (46 tests) |
| Frontend tests | `cd frontend && npm test` (84 tests) |
| Typecheck | `cd frontend && npm run typecheck` |
| Build | `cd frontend && npm run build` |

## Pages

`/` home · `/search` catalog search · `/books/:id` detail · `/read/:id` reader ·
`/dashboard` account panel · `/login`, `/register` · `/about`, `/contact`

## Documentation

- `srs.md` — Persian software requirements (authoritative product scope)
- `AGENTS.md` — governance rules and canonical structure
- `Task-List.md` — feature gate checklist
- `docs/REQUIREMENTS-TRACE.md` — requirement to feature map
- `docs/architecture/SAD.md` — software architecture document
- `docs/adr/` — architecture decision records (ADR-0013 covers the API session model)

Last updated: 2026-11-28


---

<a id="dashboard-specification"></a>

# dashboard-specification

> منبع: `docs/dashboard-specification.md`

# مشخصات داشبوردها و پنل‌های کتابخانهٔ دیجیتال

نسخه: ۱ — آذر ۱۴۰۵ · مرتبط با FEAT-012، FEAT-022، FEAT-026، FEAT-027
مراجع: `docs/role-permission-matrix.md`، `docs/user-journey.md`،
`DATABASE-DESIGN.md`، `specs/FEAT-027-rbac-dashboards/`

---

## ۱. گروه‌های کاربری و امکانات مورد نیاز

| گروه | هدف از استفاده | فعالیت‌ها | اطلاعات مورد نیاز | ثبت/ویرایش | گزارش | محدودیت |
|------|----------------|-----------|-------------------|------------|-------|----------|
| مدیر سیستم (`super_admin`) | راهبری کامل کتابخانه | مدیریت کاتالوگ، حساب‌ها، نقش‌ها، مشاهدهٔ فروش | شاخص‌ها، کاربران و نقش‌ها، سفارش‌ها، تاریخچه | کتاب، وضعیت کاربر، نقش‌ها و مجوزها | نمای کلی، تاریخچهٔ فعالیت | نمی‌تواند نقش مدیر سیستم را از خودش بگیرد |
| مدیر محتوا (`content_manager`) | گردش روزمرهٔ کاتالوگ | افزودن/ویرایش/حذف کتاب، دیدن آمار | فهرست کتاب‌ها، شاخص‌ها، تاریخچه | فقط کتاب | نمای کلی، تاریخچه | بدون دسترسی به کاربران و نقش‌ها |
| پشتیبان فروش (`support_agent`) | پاسخ به کاربران و پیگیری فروش | بررسی حساب‌ها، سفارش‌ها، آمار | کاربران با فعالیت، سفارش‌های اخیر | ندارد (فقط مشاهده) | نمای کلی، تاریخچه | بدون تغییر کاتالوگ/نقش/وضعیت حساب |
| کاربر عادی (`member`) | خرید و مطالعه | جست‌وجو، خرید، مطالعه، علاقه‌مندی، شارژ کیف پول | کتابخانه، کیف پول، سفارش‌ها | پروفایل، پیشرفت مطالعه، علاقه‌مندی | خلاصهٔ حساب | بدون هیچ دسترسی به `/admin` |

هر حساب می‌تواند چند نقش داشته باشد؛ دسترسی مؤثر = اجتماع مجوزهای نقش‌های فعال.

---

## ۲. ساختار منوها

### ۲.۱ پنل مدیریت (`/admin`)

```
پنل مدیریت
├── مدیریت کتابخانه
│   ├── نمای کلی                (stats.read)
│   ├── کتاب‌ها                  (books.read)   [بج: تعداد کتاب‌ها]
│   ├── کاربران                 (users.read)   [بج: تعداد کاربران]
│   ├── نقش‌ها و مجوزها          (roles.read)
│   └── تاریخچهٔ فعالیت          (audit.read)
└── حساب
    ├── پنل من → /dashboard
    └── بازگشت به سایت → /
```

منو از `visibleSections` ساخته می‌شود: آیتمی که مجوزش در حساب نباشد اصلاً رندر
نمی‌شود، و اگر بخش فعال مجاز نباشد اولین بخش مجاز انتخاب می‌شود.

| نقش | آیتم‌های قابل مشاهده |
|-----|----------------------|
| مدیر سیستم | هر پنج بخش |
| مدیر محتوا | نمای کلی، کتاب‌ها، تاریخچهٔ فعالیت |
| پشتیبان فروش | نمای کلی، کاربران، تاریخچهٔ فعالیت |
| کاربر عادی | هیچ (مسیر `/admin` به `/dashboard` هدایت می‌شود) |

### ۲.۲ پنل کاربر (`/dashboard`)

```
پنل من
├── کتابخانه
│   ├── خلاصه
│   ├── کتابخانهٔ من        (library.read)
│   └── علاقه‌مندی‌ها       (favorites.manage)
├── خرید
│   ├── کیف پول             (wallet.read)
│   └── سفارش‌ها            (orders.create)
└── حساب
    ├── حساب کاربری          (profile.edit)
    └── بازگشت به سایت
```

---

## ۳. مشخصات صفحات پنل مدیریت

### ۳.۱ نمای کلی

| مورد | مشخصات |
|------|--------|
| عنوان و هدف | «نمای کلی» — تصویر فوری از سلامت کاتالوگ و فروش |
| شاخص‌های کلیدی | کتاب‌ها، کاربران، سفارش‌ها، درآمد (تومان)، کتاب فروخته‌شده |
| جدول‌ها | «آخرین سفارش‌ها»: کد، مشتری، تاریخ، مبلغ، وضعیت |
| فیلتر/جست‌وجو | ندارد (جست‌وجو در بخش کتاب‌ها) |
| نمودار/گزارش | کارت‌های عددی؛ نمودار روند در FEAT-016 |
| فرم‌ها | ندارد |
| عملیات | مرور سفارش‌ها، رفتن به کتاب‌ها/کاربران |
| حالت‌ها | بارگذاری: «در حال بارگذاری اطلاعات مدیریت…» · بدون داده: «هنوز سفارشی ثبت نشده است.» · خطا: `role="alert"` «اطلاعات مدیریت بارگذاری نشد.» |
| دسترسی | `stats.read` |
| ارتباط | API `/admin/stats`؛ بج‌های منو از همین پاسخ پر می‌شوند |

### ۳.۲ کتاب‌ها

| مورد | مشخصات |
|------|--------|
| عنوان و هدف | مدیریت کاتالوگ: افزودن، ویرایش، حذف |
| اطلاعات کلیدی | عنوان، نویسنده، مترجم، ناشر، دسته، قیمت، تخفیف، برچسب‌های تازه/پرفروش/پیشنهاد ویژه |
| جدول | فهرست کتاب‌ها با عملیات هر ردیف |
| فیلتر/جست‌وجو | جست‌وجوی فارسی «عنوان، نویسنده یا ناشر» (نرمال‌سازی حروف و نیم‌فاصله) |
| نمودار | ندارد |
| فرم‌ها | «فرم کتاب» برای ایجاد و ویرایش؛ اعتبارسنجی سمت سرور (عنوان/نویسنده/ناشر اجباری، قیمت ≥ ۰، تخفیف ۰–۹۰) |
| عملیات | کتاب جدید، ویرایش، حذف با تأیید دو مرحله‌ای |
| حالت‌ها | خالی: «کتابی با این عنوان پیدا نشد.» · خطا: پیام فارسی سرور · موفقیت: `role="status"` |
| دسترسی | خواندن `books.read`؛ نوشتن `books.create/update/delete` (دکمه‌ها بر اساس مجوز رندر می‌شوند) |
| ارتباط | `/admin/books` (لیست/ایجاد/ویرایش/حذف)؛ حذف کتاب سفارش‌شده `409` |

### ۳.۳ کاربران

| مورد | مشخصات |
|------|--------|
| عنوان و هدف | مدیریت حساب‌ها و مسئولیت‌ها |
| اطلاعات کلیدی | نام، ایمیل، نقش نمایشی، نقش‌های RBAC، تعداد کتابخانه، تعداد سفارش، وضعیت |
| جدول | همهٔ حساب‌ها به ترتیب شناسه |
| فیلتر/جست‌وجو | نسخهٔ فعلی ندارد؛ فیلتر نقش در FEAT-016 |
| فرم‌ها | «فرم نقش‌های کاربر»: چک‌باکس چند نقش + ذخیره |
| عملیات | تغییر نقش نمایشی (سازگاری قدیمی)، فعال/غیرفعال، تخصیص چند نقش |
| حالت‌ها | خالی: «کاربری ثبت نشده است.» · خطا: پیام سرور (مثلاً آخرین مدیر سیستم) |
| دسترسی | `users.read`؛ تغییر وضعیت `users.update`؛ تخصیص نقش `users.roles.manage` |
| ارتباط | `PATCH /admin/users/{id}` و `PUT /admin/users/{id}/roles`؛ هر تخصیص در تاریخچه ثبت می‌شود |

### ۳.۴ نقش‌ها و مجوزها

| مورد | مشخصات |
|------|--------|
| عنوان و هدف | مشاهده و ویرایش ماتریس نقش/مجوز |
| اطلاعات کلیدی | نام، شناسهٔ یکتا، تعداد مجوز، تعداد کاربر، فعال/غیرفعال، سیستمی بودن |
| جدول | همهٔ نقش‌ها |
| فرم‌ها | «فرم نقش جدید» (شناسهٔ انگلیسی + نام) و «فرم مجوزهای نقش» (چک‌باکس گروه‌بندی‌شده بر اساس گروه مجوز) |
| عملیات | ساخت نقش، تغییر مجوزها، حذف نقش سفارشی بدون کاربر |
| حالت‌ها | بارگذاری: «در حال بارگذاری نقش‌ها…» · خالی: «نقشی تعریف نشده است.» · خطا: «اطلاعات نقش‌ها بارگذاری نشد.» |
| دسترسی | `roles.read`؛ ویرایش `roles.manage`؛ مجوزهای `super_admin` قفل است |
| ارتباط | `/admin/roles`, `/admin/roles/{id}/permissions`, `/admin/permissions` |

### ۳.۵ تاریخچهٔ فعالیت

| مورد | مشخصات |
|------|--------|
| عنوان و هدف | نظارت بر تغییرات حساس |
| اطلاعات کلیدی | زمان، کاربر عامل، اقدام، نوع/شناسهٔ موضوع، جزئیات |
| جدول | آخرین ۵۰ رویداد (حداکثر ۱۰۰) |
| فیلتر/جست‌وجو | فعلاً ندارد؛ در FEAT-016 |
| دسترسی | `audit.read` |
| حالت‌ها | خالی: «هنوز رویدادی ثبت نشده است.» · خطا: «تاریخچهٔ فعالیت بارگذاری نشد.» |
| ارتباط | `GET /admin/audit`؛ نوشتن در همان تراکنش عمل اصلی |

---

## ۴. مشخصات صفحات پنل کاربر

| صفحه | هدف | اطلاعات/شاخص | عملیات | دسترسی | حالت‌ها |
|------|------|---------------|--------|--------|---------|
| خلاصه | نمای سریع حساب | تعداد کتاب، در حال مطالعه، علاقه‌مندی، موجودی | رفتن به بخش‌ها | — | بارگذاری/خطای API |
| کتابخانهٔ من | ادامهٔ مطالعه | کارت هر کتاب + درصد پیشرفت + آخرین مطالعه | ادامهٔ خواندن، ثبت پیشرفت | `library.read` | خالی: پیام دعوت به خرید |
| علاقه‌مندی‌ها | فهرست نشان‌شده‌ها | کارت کتاب‌ها | حذف از علاقه‌مندی، خرید | `favorites.manage` | خالی: «هنوز کتابی نشان نکرده‌اید.» |
| کیف پول | موجودی و گردش | موجودی + تراکنش‌ها | شارژ (۱ تا ۱۰ میلیون تومان) | `wallet.read`, `wallet.topup` | خطای اعتبارسنجی |
| سفارش‌ها | تاریخچهٔ خرید | کد، مبلغ، وضعیت، تعداد کتاب | مشاهدهٔ جزئیات | `orders.create` | خالی: «سفارشی ثبت نشده است.» |
| حساب کاربری | مشخصات | نام، ایمیل، نقش‌ها | خروج | `profile.edit` | — |
| خواندن (`/read/:id`) | مطالعهٔ متن | عنوان، متن، پیشرفت | تغییر فونت/فاصله، ذخیرهٔ پیشرفت | `library.read` | کتاب قفل‌شده: پیام خرید |

---

## ۵. قواعد تجربهٔ کاربری

1. **بازخورد فوری:** هر عمل موفق پیام `role="status"` و هر خطا پیام `role="alert"` نشان می‌دهد.
2. **حذف دو مرحله‌ای:** حذف کتاب و نقش ابتدا «تأیید/انصراف» می‌خواهد.
3. **حالت‌های سه‌گانه:** هر فهرست حالت بارگذاری، خالی و خطا دارد؛ خطا جای داده را نمی‌گیرد.
4. **دسترسی خوانا:** عملی که مجوزش نیست رندر نمی‌شود؛ اگر کاربر آدرس `/admin` را دستی باز کند، به `/dashboard` می‌رود و سرور هم `403` می‌دهد.
5. **واکنش‌گرایی:** پنل با `grid` و شکست ستون در ۹۶۰px به یک‌ستونی تبدیل می‌شود؛ جدول‌ها در `.admin-table-wrap` افقی اسکرول می‌شوند تا در موبایل صفحه به‌هم نریزد.
6. **زبان و اعداد:** همهٔ متن‌ها فارسی و اعداد با `fa-IR` قالب‌بندی می‌شوند؛ تاریخ با تقویم فارسی نمایش داده می‌شود.
7. **تم روشن/تاریک:** رنگ‌ها فقط از متغیرهای CSS استفاده می‌کنند (FEAT-021).

---

## ۶. نگاشت صفحه → API → جدول

| صفحه | API | جدول‌های درگیر |
|------|-----|----------------|
| نمای کلی | `GET /admin/stats` | `books`, `users`, `orders`, `orders_items`, `library_items` |
| کتاب‌ها | `/admin/books` | `books`, `favorites`, `library_items`, `order_items` |
| کاربران | `/admin/users`, `PATCH`, `PUT roles` | `users`, `user_roles`, `library_items`, `orders` |
| نقش‌ها | `/admin/roles`, `/admin/permissions` | `roles`, `permissions`, `role_permissions`, `user_roles` |
| تاریخچه | `GET /admin/audit` | `audit_logs`, `users` |
| پنل کاربر | `/me/*` | `library_items`, `favorites`, `wallets`, `wallet_transactions`, `orders` |


---

<a id="user-journey"></a>

# user-journey

> منبع: `docs/user-journey.md`

# مسیرهای کاربری و نمودارهای جریان

مرتبط با FEAT-001، FEAT-008، FEAT-010، FEAT-012، FEAT-018، FEAT-026، FEAT-027.

---

## ۱. ورود و هدایت بر اساس نقش

```mermaid
flowchart TD
    A[باز کردن سایت] --> B{توکن معتبر دارد؟}
    B -- خیر --> C[صفحهٔ خانه / دکمهٔ ورود]
    C --> D[فرم ورود: ایمیل و رمز]
    D --> E{اعتبارسنجی سرور}
    E -- خطا --> F[پیام «ایمیل یا رمز عبور نادرست است»]
    F --> D
    E -- حساب غیرفعال --> G[پیام «این حساب غیرفعال شده است»]
    E -- موفق --> H[ذخیرهٔ توکن + کاربر با roles و permissions]
    B -- بله --> H
    H --> I{مجوز dashboard.view دارد؟}
    I -- بله --> J[/admin — پنل مدیریت/]
    I -- خیر --> K[/dashboard — پنل من/]
    J --> L[انتخاب بخش مجاز از منو]
    K --> M[کتابخانه / کیف پول / سفارش‌ها]
```

نکته: آدرس `/` برای کاربر واردشده هم به پنل نقش خودش هدایت می‌شود (FEAT-026).

---

## ۲. سفر کاربر عادی: خرید و مطالعه

```mermaid
flowchart TD
    A[ورود به پنل من] --> B[جست‌وجو یا مرور کاتالوگ]
    B --> C[صفحهٔ کتاب: معرفی، فهرست، نمونه]
    C --> D{قبلاً خریده؟}
    D -- بله --> E[ادامهٔ مطالعه در /read/:id]
    D -- خیر --> F[افزودن به سبد/خرید]
    F --> G{موجودی کیف پول کافی است؟}
    G -- خیر --> H[شارژ کیف پول]
    H --> F
    G -- بله --> I[ثبت سفارش و کسر موجودی]
    I --> J[کتاب به کتابخانه اضافه می‌شود]
    J --> K[پیام موفقیت + کد سفارش]
    K --> E
    E --> L[ذخیرهٔ پیشرفت مطالعه]
    L --> M[نمایش درصد در کارت کتابخانه]
```

خطاهای مسیر: کتاب ناموجود (`404`)، خرید تکراری (`409`)، موجودی ناکافی (`400`)،
قطع ارتباط (پیام «ارتباط با سرور برقرار نشد»).

---

## ۳. سفر مدیر محتوا: افزودن کتاب

```mermaid
flowchart TD
    A[ورود] --> B{مجوز books.create دارد؟}
    B -- خیر --> C[403 از سرور / منو بدون دکمه]
    B -- بله --> D[بخش کتاب‌ها → «کتاب جدید»]
    D --> E[تکمیل فرم: عنوان، نویسنده، ناشر، دسته، قیمت]
    E --> F{اعتبارسنجی}
    F -- خطا --> G[نمایش خطای فیلد/سرور]
    G --> E
    F -- معتبر --> H[POST /admin/books]
    H --> I{سرور پذیرفت؟}
    I -- خطا --> G
    I -- 201 --> J[بستن فرم، تازه‌سازی فهرست و آمار]
    J --> K[پیام «کتاب جدید اضافه شد.»]
    K --> L[ثبت در audit_logs: book.created]
```

مسیر ویرایش مشابه است (`PUT`، پیام «کتاب ویرایش شد.») و حذف ابتدا تأیید
می‌خواهد و در صورت وجود سفارش `409` با پیام «این کتاب در سفارش‌ها ثبت شده است».

---

## ۴. سفر مدیر سیستم: واگذاری مسئولیت

```mermaid
flowchart TD
    A[ورود مدیر سیستم] --> B[کاربران]
    B --> C[انتخاب کاربر → «نقش‌ها»]
    C --> D[تیک‌زدن نقش‌های مورد نظر]
    D --> E[PUT /admin/users/id/roles]
    E --> F{سرور بررسی می‌کند}
    F -- نقش ناشناخته --> G[422 + پیام فارسی]
    F -- حذف نقش آخرین مدیر --> H[400: باید حداقل یک مدیر سیستم فعال بماند]
    F -- حذف نقش خودش --> I[400: نمی‌توانید نقش مدیر سیستم را از خودتان بگیرید]
    F -- مجاز --> J[جایگزینی user_roles + آینهٔ users.role]
    J --> K[ثبت role/user.roles.updated در تاریخچه]
    K --> L[پیام «نقش‌های … ذخیره شد»]
    L --> M[درخواست بعدی کاربر با مجوزهای تازه سنجیده می‌شود]
```

دسترسی کاربر پس از تغییر، بدون ورود دوباره و با همان توکن تغییر می‌کند، چون
مجوزها در هر درخواست از پایگاه داده خوانده می‌شوند.

---

## ۵. سفر ساخت نقش سفارشی و تغییر ماتریس

```mermaid
flowchart TD
    A[نقش‌ها و مجوزها] --> B{مجوز roles.manage دارد؟}
    B -- خیر --> C[فقط مشاهده: دکمه‌ها رندر نمی‌شوند]
    B -- بله --> D[فرم نقش جدید: شناسهٔ انگلیسی + نام]
    D --> E[POST /admin/roles]
    E --> F{شناسهٔ تکراری؟}
    F -- بله --> G[409 → پیام]
    F -- خیر --> H[نقش با صفر مجوز ساخته می‌شود]
    H --> I[«ویرایش مجوزها» → چک‌باکس گروه‌بندی‌شده]
    I --> J[PUT /admin/roles/id/permissions]
    J --> K[ثبت role.permissions.updated]
    K --> L[نقش برای تخصیص در فرم کاربران ظاهر می‌شود]
```

محدودیت‌ها: نقش‌های سیستمی حذف/غیرفعال نمی‌شوند؛ مجوزهای `super_admin` قفل است؛
نقش دارای کاربر حذف نمی‌شود (`409`).

---

## ۶. دسترسی غیرمجاز

```mermaid
flowchart TD
    A[کاربر با نقش member] --> B{درخواست به /admin}
    B -- از رابط --> C[beforeEach: هدایت به /dashboard]
    B -- مستقیم به API --> D[require_permission]
    D --> E{مجوز دارد؟}
    E -- بله --> F[پاسخ 200]
    E -- خیر --> G[403: «شما مجوز لازم برای این عملیات را ندارید»]
    G --> H[کلاینت پیام فارسی را نشان می‌دهد، بدون افشای ساختار]
```

---

## ۷. توالی درخواست مجوز (نمای فنی)

```mermaid
sequenceDiagram
    participant U as مرورگر (Vue)
    participant A as FastAPI
    participant R as services/rbac
    participant D as SQLite
    U->>A: GET /api/v1/admin/roles + Bearer token
    A->>A: decode token → user_id
    A->>R: require_permission("roles.read")
    R->>D: user_roles ⨝ role_permissions ⨝ permissions (فقط نقش‌های فعال)
    D-->>R: مجموعهٔ مجوزها
    alt مجوز موجود
        R-->>A: کاربر مجاز
        A->>D: select roles + شمارش کاربران
        A-->>U: 200 + JSON
    else بدون مجوز
        R-->>A: 403
        A-->>U: 403 + پیام فارسی
    end
```

---

## ۸. سفر مدیر (نمودار تجربه)

```mermaid
journey
    title یک روز کاری مدیر سیستم
    section صبح
      ورود به پنل: 5: مدیر
      بررسی شاخص‌ها: 4: مدیر
      مرور سفارش‌های اخیر: 4: مدیر
    section کاتالوگ
      افزودن کتاب تازه: 3: مدیر
      ویرایش قیمت: 4: مدیر
    section تیم
      تخصیص نقش به همکار جدید: 4: مدیر
      برداشتن نقش از همکار قبلی: 3: مدیر
      مرور تاریخچهٔ تغییرات: 5: مدیر
```

---

## ۹. بازخورد پایان هر مسیر

| مسیر | بازخورد موفقیت | بازخورد خطا |
|------|----------------|-------------|
| ورود | ورود به پنل نقش | «ایمیل یا رمز عبور نادرست است» / «حساب غیرفعال» |
| خرید | کد سفارش + موجودی تازه | «موجودی کیف پول کافی نیست» |
| افزودن/ویرایش کتاب | «کتاب جدید اضافه شد.» / «کتاب ویرایش شد.» | پیام فیلد یا سرور |
| حذف کتاب | «کتاب حذف شد.» | «در سفارش‌ها ثبت شده است» |
| تخصیص نقش | «نقش‌های … ذخیره شد.» | «باید حداقل یک مدیر سیستم فعال باشد» |
| ذخیرهٔ مجوزها | «مجوزهای «…» ذخیره شد.» | «مجوزهای نقش سیستمی … قابل تغییر نیستند» |
| دسترسی غیرمجاز | — | `403` با پیام فارسی |


---

<a id="database-design"></a>

# database-design

> منبع: `DATABASE-DESIGN.md`

# طراحی پایگاه دادهٔ کتابخانهٔ دیجیتال

نسخه: ۲ (افزودن RBAC و تاریخچهٔ فعالیت) · آذر ۱۴۰۵
پیاده‌سازی: SQLAlchemy 2.0 async روی SQLite (`backend/app/models.py`)
اهداف: پوشش کامل نیازهای فعلی، قابلیت افزودن نقش/مجوز/کاربر بدون تغییر ساختار،
و سازگاری با PostgreSQL برای مهاجرت آینده (ADR-0002، ADR-0015).

---

## ۱. اصول طراحی

1. **کلید اصلی عددی و درونی** برای موجودیت‌های تراکنشی؛ جدول‌هایی که شناسهٔ
   عمومی دارند (`books.id`) از شناسهٔ متنی کوتاه استفاده می‌کنند.
2. **کلید خارجی با `ON DELETE`** برای یکپارچگی: داده‌های فرزند با حذف والد پاک
   می‌شوند یا `SET NULL` می‌شوند (تاریخچهٔ فعالیت نباید با حذف کاربر از دست برود).
3. **محدودیت یکتایی** روی هر جفت رابطه‌ای (علاقه‌مندی، کتابخانه، نقش کاربر، مجوز نقش).
4. **کاتالوگ مجوز در کد، تخصیص در پایگاه داده**: `permissions` آینهٔ
   `backend/app/core/permissions.py` است تا استقرار تازه همیشه با کد هم‌خوان باشد.
5. **بدون SQL اختصاصی SQLite**: نوع‌های استاندارد (INTEGER/VARCHAR/TEXT/BOOLEAN/
   DATETIME) و JSON که در PostgreSQL به `jsonb` نگاشت می‌شود.
6. **حذف نرم نهفته نیست**: کاربر «غیرفعال» می‌شود (`is_active`) و حذف فیزیکی
   انجام نمی‌شود تا سفارش‌ها و تاریخچه معنا داشته باشند.

---

## ۲. فهرست موجودیت‌ها

| # | جدول | هدف |
|---|------|-----|
| 1 | `users` | حساب‌های کاربری (همهٔ نقش‌ها) |
| 2 | `wallets` | کیف پول هر کاربر (۱:۱) |
| 3 | `wallet_transactions` | گردش مالی کیف پول |
| 4 | `books` | کاتالوگ کتاب‌های متنی |
| 5 | `favorites` | علاقه‌مندی‌های کاربر (چندبه‌چند کاربر–کتاب) |
| 6 | `library_items` | کتابخانهٔ خریداری‌شده + پیشرفت مطالعه |
| 7 | `orders` | سفارش‌های خرید |
| 8 | `order_items` | اقلام هر سفارش |
| 9 | `permissions` | کاتالوگ مجوزها |
| 10 | `roles` | نقش‌ها (بستهٔ مجوز) |
| 11 | `role_permissions` | ماتریس نقش–مجوز |
| 12 | `user_roles` | تخصیص چند نقش به کاربر |
| 13 | `audit_logs` | تاریخچهٔ تغییرات حساس |

---

## ۳. مشخصات ستون‌ها

### ۳.۱ `users`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `email` | VARCHAR(255) | خیر | — | یکتا و ایندکس‌شده؛ ورود با آن |
| `full_name` | VARCHAR(120) | خیر | — | نام نمایشی |
| `password_hash` | VARCHAR(255) | خیر | — | Argon2id |
| `role` | VARCHAR(20) | خیر | `'user'` | نقش نمایشی قدیمی؛ از `user_roles` آینه می‌شود |
| `is_active` | BOOLEAN | خیر | `true` | غیرفعال = بدون ورود و بدون توکن معتبر |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان ثبت |

### ۳.۲ `wallets`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `user_id` | INTEGER | خیر | — | **FK → users.id** `ON DELETE CASCADE`، یکتا (۱:۱) |
| `balance` | INTEGER | خیر | `0` | موجودی به تومان (باید ≥ ۰ بماند؛ در سرویس کنترل می‌شود) |

### ۳.۳ `wallet_transactions`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `wallet_id` | INTEGER | خیر | — | **FK → wallets.id** CASCADE |
| `title` | VARCHAR(200) | خیر | — | شرح («شارژ کیف پول»، «خرید …») |
| `amount` | INTEGER | خیر | — | مثبت = شارژ، منفی = خرید |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان تراکنش |

### ۳.۴ `books`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | VARCHAR(40) | خیر | — | **PK** (`b1`، `kb24`، …) |
| `title` | VARCHAR(200) | خیر | — | عنوان |
| `author` | VARCHAR(160) | خیر | — | نویسنده |
| `translator` | VARCHAR(160) | بله | NULL | مترجم |
| `publisher` | VARCHAR(160) | خیر | — | ناشر |
| `category` | VARCHAR(40) | خیر | — | دسته (ایندکس) |
| `price` | INTEGER | خیر | `0` | قیمت پایه؛ ۰ = رایگان |
| `discount_percent` | INTEGER | بله | NULL | ۰–۹۰ |
| `is_new` / `is_bestseller` / `is_special_offer` | BOOLEAN | خیر | `false` | برچسب‌های نمایش |
| `description` | TEXT | خیر | `''` | معرفی |
| `toc` | JSON | خیر | `[]` | فهرست فصل‌ها |
| `sample` | TEXT | خیر | `''` | نمونهٔ متن |
| `content` | TEXT | خیر | `''` | متن کامل (فقط برای خریدار) |
| `rating` | FLOAT | خیر | `0` | میانگین امتیاز |
| `rating_count` | INTEGER | خیر | `0` | تعداد امتیاز |
| `search_text` | TEXT | خیر | `''` | «عنوان نویسنده ناشر» نرمال‌شده برای جست‌وجوی فارسی |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان ثبت |

### ۳.۵ `favorites`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `user_id` | INTEGER | خیر | — | **FK → users.id** CASCADE، ایندکس |
| `book_id` | VARCHAR(40) | خیر | — | **FK → books.id** CASCADE، ایندکس |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان افزودن |

محدودیت: `UNIQUE(user_id, book_id)` — افزودن دوباره ممکن نیست.

### ۳.۶ `library_items`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `user_id` | INTEGER | خیر | — | **FK → users.id** CASCADE، ایندکس |
| `book_id` | VARCHAR(40) | خیر | — | **FK → books.id** CASCADE، ایندکس |
| `progress` | INTEGER | خیر | `0` | درصد مطالعه ۰–۱۰۰ |
| `purchased_at` | DATETIME(tz) | خیر | `utcnow` | زمان خرید/افزودن |
| `last_read_at` | DATETIME(tz) | خیر | `utcnow` | آخرین مطالعه |

محدودیت: `UNIQUE(user_id, book_id)`.

### ۳.۷ `orders`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** (کد نمایشی `ORD-1000+id`) |
| `user_id` | INTEGER | خیر | — | **FK → users.id** CASCADE، ایندکس |
| `total` | INTEGER | خیر | `0` | مبلغ نهایی (پس از تخفیف، محاسبهٔ سرور) |
| `status` | VARCHAR(20) | خیر | `'paid'` | `paid` / `pending` |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان ثبت |

### ۳.۸ `order_items`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `order_id` | INTEGER | خیر | — | **FK → orders.id** CASCADE |
| `book_id` | VARCHAR(40) | خیر | — | **FK → books.id** CASCADE (حذف کتابِ سفارش‌شده مسدود می‌شود) |
| `price` | INTEGER | خیر | `0` | قیمت واحد در لحظهٔ خرید |

### ۳.۹ `permissions`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `key` | VARCHAR(60) | خیر | — | **یکتا**، مثلاً `books.update` |
| `label` | VARCHAR(120) | خیر | — | عنوان فارسی برای ماتریس |
| `group_name` | VARCHAR(60) | خیر | — | گروه نمایشی (ایندکس) |
| `description` | VARCHAR(300) | خیر | `''` | توضیح |

### ۳.۱۰ `roles`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `key` | VARCHAR(40) | خیر | — | **یکتا** (`super_admin`, `content_manager`, …) |
| `name` | VARCHAR(80) | خیر | — | نام نمایشی |
| `description` | VARCHAR(300) | خیر | `''` | مسئولیت‌ها |
| `is_system` | BOOLEAN | خیر | `false` | نقش سیستمی: حذف/غیرفعال‌سازی ممنوع |
| `is_active` | BOOLEAN | خیر | `true` | نقش غیرفعال مجوز نمی‌دهد |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان ساخت |

### ۳.۱۱ `role_permissions` (جدول واسط)
| ستون | نوع | NULL | توضیح |
|------|-----|:----:|-------|
| `role_id` | INTEGER | خیر | **PK مرکب**، **FK → roles.id** CASCADE |
| `permission_id` | INTEGER | خیر | **PK مرکب**، **FK → permissions.id** CASCADE |

### ۳.۱۲ `user_roles` (جدول واسط)
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `user_id` | INTEGER | خیر | — | **PK مرکب**، **FK → users.id** CASCADE |
| `role_id` | INTEGER | خیر | — | **PK مرکب**، **FK → roles.id** CASCADE |
| `assigned_at` | DATETIME(tz) | خیر | `utcnow` | زمان تخصیص |
| `assigned_by_id` | INTEGER | بله | NULL | **FK → users.id** `SET NULL` — چه کسی نقش را داد |

> وجود دو کلید خارجی به `users` در یک جدول، در SQLAlchemy نیاز به `primaryjoin`/
> `secondaryjoin` صریح دارد؛ در مدل اعمال شده است.

### ۳.۱۳ `audit_logs`
| ستون | نوع | NULL | پیش‌فرض | توضیح |
|------|-----|:----:|---------|-------|
| `id` | INTEGER | خیر | خودافزا | **PK** |
| `actor_id` | INTEGER | بله | NULL | **FK → users.id** `SET NULL` (ایندکس) |
| `actor_email` | VARCHAR(255) | خیر | `'system'` | ایمیل در لحظهٔ رویداد (حتی اگر حساب حذف شود) |
| `action` | VARCHAR(60) | خیر | — | `role.created`، `user.roles.updated`، … (ایندکس) |
| `entity_type` | VARCHAR(40) | خیر | `''` | `role` / `user` / `book` |
| `entity_id` | VARCHAR(40) | خیر | `''` | شناسهٔ موضوع |
| `detail` | TEXT | خیر | `''` | جزئیات خوانا |
| `created_at` | DATETIME(tz) | خیر | `utcnow` | زمان رویداد (ایندکس) |

---

## ۴. ارتباط‌ها

| رابطه | نوع | پیاده‌سازی |
|-------|-----|------------|
| کاربر — کیف پول | ۱:۱ | `wallets.user_id` یکتا |
| کیف پول — تراکنش‌ها | ۱:n | `wallet_transactions.wallet_id` |
| کاربر — علاقه‌مندی — کتاب | n:m | `favorites` |
| کاربر — کتابخانه — کتاب | n:m (+ ویژگی پیشرفت) | `library_items` |
| کاربر — سفارش | ۱:n | `orders.user_id` |
| سفارش — اقلام | ۱:n | `order_items.order_id` |
| کتاب — اقلام سفارش | ۱:n | `order_items.book_id` |
| کاربر — نقش | n:m | `user_roles` |
| نقش — مجوز | n:m | `role_permissions` |
| کاربر — تاریخچه | ۱:n | `audit_logs.actor_id` (SET NULL) |

---

## ۵. نمودار ERD

```mermaid
erDiagram
    users ||--o| wallets : "دارد"
    users ||--o{ favorites : "نشان می‌کند"
    users ||--o{ library_items : "می‌خرد"
    users ||--o{ orders : "ثبت می‌کند"
    users ||--o{ user_roles : "دارد"
    users ||--o{ audit_logs : "عامل رویداد"

    wallets ||--o{ wallet_transactions : "گردش"

    books ||--o{ favorites : "نشان داده می‌شود"
    books ||--o{ library_items : "در کتابخانه"
    books ||--o{ order_items : "فروخته می‌شود"

    orders ||--o{ order_items : "شامل"

    roles ||--o{ user_roles : "تخصیص"
    roles ||--o{ role_permissions : "دارد"
    permissions ||--o{ role_permissions : "در"

    users {
        int id PK
        string email UK
        string full_name
        string password_hash
        string role "نمایشی/قدیمی"
        bool is_active
        datetime created_at
    }
    wallets {
        int id PK
        int user_id FK,UK
        int balance
    }
    wallet_transactions {
        int id PK
        int wallet_id FK
        string title
        int amount
        datetime created_at
    }
    books {
        string id PK
        string title
        string author
        string translator
        string publisher
        string category
        int price
        int discount_percent
        bool is_new
        bool is_bestseller
        bool is_special_offer
        text description
        json toc
        text sample
        text content
        float rating
        int rating_count
        text search_text
        datetime created_at
    }
    favorites {
        int id PK
        int user_id FK
        string book_id FK
        datetime created_at
    }
    library_items {
        int id PK
        int user_id FK
        string book_id FK
        int progress
        datetime purchased_at
        datetime last_read_at
    }
    orders {
        int id PK
        int user_id FK
        int total
        string status
        datetime created_at
    }
    order_items {
        int id PK
        int order_id FK
        string book_id FK
        int price
    }
    permissions {
        int id PK
        string key UK
        string label
        string group_name
        string description
    }
    roles {
        int id PK
        string key UK
        string name
        string description
        bool is_system
        bool is_active
        datetime created_at
    }
    role_permissions {
        int role_id PK,FK
        int permission_id PK,FK
    }
    user_roles {
        int user_id PK,FK
        int role_id PK,FK
        datetime assigned_at
        int assigned_by_id FK
    }
    audit_logs {
        int id PK
        int actor_id FK
        string actor_email
        string action
        string entity_type
        string entity_id
        text detail
        datetime created_at
    }
```

---

## ۶. ایندکس‌ها و محدودیت‌ها

| جدول | ایندکس/محدودیت | دلیل |
|------|----------------|------|
| `users` | `UNIQUE(email)` | ورود و جلوگیری از ثبت تکراری |
| `books` | `INDEX(category)` | فیلتر دسته |
| `books` | `INDEX(search_text)` پیشنهادی برای مرحلهٔ بعد | جست‌وجوی `LIKE` روی کاتالوگ بزرگ |
| `favorites` | `UNIQUE(user_id, book_id)` + ایندکس `user_id`, `book_id` | جلوگیری از تکرار و لیست سریع |
| `library_items` | `UNIQUE(user_id, book_id)` + ایندکس‌ها | یک نسخه در کتابخانه |
| `orders` | `INDEX(user_id)` | تاریخچهٔ سفارش کاربر |
| `permissions` | `UNIQUE(key)` + `INDEX(group_name)` | یکتایی کلید و گروه‌بندی ماتریس |
| `roles` | `UNIQUE(key)` | شناسهٔ یکتای نقش |
| `role_permissions` | `PK(role_id, permission_id)` | بدون تکرار |
| `user_roles` | `PK(user_id, role_id)` | بدون تکرار تخصیص |
| `audit_logs` | `INDEX(created_at)`, `INDEX(action)`, `INDEX(actor_id)` | فهرست زمانی و فیلتر |

محدودیت‌های منطقی که در سرویس اعمال می‌شوند (نه در DB، چون به وضعیت وابسته‌اند):
موجودی کیف پول منفی نشود؛ قیمت/تخفیف در محدودهٔ مجاز؛ حداقل یک مدیر سیستم فعال؛
نقش سیستمی حذف نشود؛ کتابِ سفارش‌شده حذف نشود.

---

## ۷. یادداشت‌های SQLite و مسیر مهاجرت

- **کلید خارجی:** SQLite به‌صورت پیش‌فرض FK را اعمال نمی‌کند؛ در
  `core/database.py` روی رویداد `connect` دستور `PRAGMA foreign_keys=ON` اجرا
  می‌شود تا CASCADE/SET NULL واقعاً کار کند.
- **JSON:** ستون `toc` در SQLite به TEXT نگاشت می‌شود و در PostgreSQL به `jsonb`.
- **زمان:** همهٔ زمان‌ها UTC-aware هستند؛ نمایش با تقویم فارسی در فرانت‌اند.
- **Boolean:** SQLite با ۰/۱ ذخیره می‌کند؛ در PostgreSQL `boolean` می‌شود.
- **AUTOINCREMENT:** SQLAlchemy `INTEGER PRIMARY KEY` را در PostgreSQL به
  `SERIAL/IDENTITY` تبدیل می‌کند.
- **مهاجرت:** ساخت جدول‌ها فعلاً با `create_all` در استارت انجام می‌شود؛ برای
  محیط عملیاتی Alembic اضافه می‌شود و همین فایل مبنای migration اول است.

---

## ۸. توسعه‌پذیری

| نیاز آینده | تغییر لازم |
|------------|-------------|
| نقش جدید | فقط رکورد در `roles` (+ مجوزها) — بدون تغییر کد |
| واگذاری مسئولیت | `user_roles` — بدون تغییر کد |
| مجوز جدید | یک ردیف در کاتالوگ کد + seed (نیاز به استقرار، چون رفتار API باید پیاده شود) |
| نوع محصول جدید (صوتی) | ADR جدید؛ فعلاً کاتالوگ فقط متنی است (ADR-0012) |
| اشتراک/کد تخفیف | جداول جدید `subscriptions`/`discount_codes` بدون تغییر جداول موجود |
| چند فروشگاه/ناشر | افزودن `publisher_id` به `books` و نقش `publisher` با محدودهٔ داده |


---

<a id="role-permission-matrix"></a>

# role-permission-matrix

> منبع: `docs/role-permission-matrix.md`

# نقش‌ها، مجوزها و ماتریس دسترسی (FEAT-027)

> مرجع پیاده‌سازی: `backend/app/core/permissions.py` (کاتالوگ)، جدول‌های
> `roles`، `permissions`، `role_permissions`، `user_roles` و `audit_logs`
> (ADR-0015). هر مجوز در بک‌اند با `require_permission(...)` بررسی می‌شود؛
> مخفی‌کردن منو در فرانت‌اند فقط برای تجربهٔ کاربری است.

---

## ۱. تفکیک «کاربر» از «نقش»

- **کاربر** یک حساب با ایمیل، رمز و وضعیت فعال/غیرفعال است (جدول `users`).
- **نقش** مجموعه‌ای نام‌دار از مجوزهاست (جدول `roles`) و به هیچ شخصی گره نخورده است.
- رابطهٔ چندبه‌چند: یک کاربر چند نقش دارد (`user_roles`) و یک نقش به چند کاربر
  تخصیص می‌یابد.
- ستون قدیمی `users.role` فقط برای نمایش/سازگاری نگه داشته شده و از مجموعهٔ
  نقش‌ها آینه‌سازی می‌شود؛ منبع حقیقت `user_roles` است.

---

## ۲. نقش‌های تعریف‌شده

| شناسه | نام | مسئولیت‌ها | هدف تعریف | محدودیت‌ها |
|-------|-----|-------------|-----------|-------------|
| `super_admin` | مدیر سیستم | مدیریت کامل کاتالوگ، کاربران، نقش‌ها، مجوزها و تاریخچه | راهبری سامانه و نگهداری RBAC | مجوزهایش قابل ویرایش نیست؛ آخرین مدیر سیستم فعال قابل حذف نقش نیست؛ نمی‌تواند نقش مدیر سیستم را از خودش بگیرد |
| `content_manager` | مدیر محتوا | افزودن/ویرایش/حذف کتاب، مشاهدهٔ شاخص‌ها و تاریخچه | ادارهٔ روزمرهٔ کاتالوگ | بدون دسترسی به حساب‌ها، نقش‌ها و تخصیص نقش |
| `support_agent` | پشتیبان فروش | مشاهدهٔ کاربران، سفارش‌ها، شاخص‌ها و تاریخچه | پاسخ‌گویی به کاربران و پیگیری فروش | بدون تغییر کاتالوگ، نقش‌ها و وضعیت حساب‌ها |
| `member` | کاربر عادی | خرید، مطالعه، کیف پول، علاقه‌مندی‌ها، پروفایل | استفادهٔ عادی از کتابخانه | بدون هیچ مجوز کنسول مدیریت (`dashboard.view` ندارد) |

نقش‌های سیستمی (`is_system = true`) قابل حذف یا غیرفعال‌سازی نیستند؛ نقش‌های
سفارشی را مدیر سیستم می‌سازد و حذف می‌کند (به شرط نداشتن کاربر).

---

## ۳. کاتالوگ مجوزها

| مجوز | عنوان | گروه |
|------|-------|------|
| `dashboard.view` | ورود به کنسول مدیریت | داشبورد |
| `stats.read` | مشاهدهٔ شاخص‌های کلیدی | داشبورد |
| `books.read` | مشاهدهٔ فهرست کتاب‌ها | کتاب‌ها |
| `books.create` | افزودن کتاب | کتاب‌ها |
| `books.update` | ویرایش کتاب | کتاب‌ها |
| `books.delete` | حذف کتاب | کتاب‌ها |
| `users.read` | مشاهدهٔ کاربران | کاربران |
| `users.update` | فعال/غیرفعال کردن کاربران | کاربران |
| `users.roles.manage` | تخصیص نقش به کاربران | کاربران |
| `roles.read` | مشاهدهٔ نقش‌ها و مجوزها | نقش‌ها |
| `roles.manage` | ایجاد و ویرایش نقش‌ها | نقش‌ها |
| `audit.read` | مشاهدهٔ تاریخچهٔ فعالیت | نظارت |
| `orders.read` | مشاهدهٔ سفارش‌ها | فروش |
| `library.read` | کتابخانهٔ شخصی | پنل کاربری |
| `wallet.read` | مشاهدهٔ کیف پول | پنل کاربری |
| `wallet.topup` | شارژ کیف پول | پنل کاربری |
| `orders.create` | خرید کتاب | پنل کاربری |
| `favorites.manage` | مدیریت علاقه‌مندی‌ها | پنل کاربری |
| `profile.edit` | ویرایش پروفایل | پنل کاربری |

مجوزهای جداگانه برای مشاهده/ایجاد/ویرایش/حذف/تخصیص در نظر گرفته شده‌اند، بنابراین
می‌توان نقشی ساخت که فقط بخواند یا فقط حذف کند.

---

## ۴. ماتریس نقش × مجوز

✓ = مجاز، — = غیرمجاز (پیش‌فرض: غیرمجاز)

هر عملیات، مجوز جداگانه دارد و در جدول زیر به‌صورت «مجوز» آمده است:
مشاهده = `*.read`، ایجاد = `*.create`، ویرایش = `*.update`، حذف = `*.delete`،
تخصیص نقش = `users.roles.manage`، مدیریت نقش‌ها = `roles.manage`.
پروژه قابلیت «تأیید درخواست» و «خروجی گرفتن» ندارد، پس مجوزی برای آن‌ها
تعریف نشده است.

| مجوز | مدیر سیستم | مدیر محتوا | پشتیبان فروش | کاربر عادی |
|------|:----------:|:----------:|:------------:|:----------:|
| `dashboard.view` | ✓ | ✓ | ✓ | — |
| `stats.read` | ✓ | ✓ | ✓ | — |
| `books.read` | ✓ | ✓ | — | — |
| `books.create` | ✓ | ✓ | — | — |
| `books.update` | ✓ | ✓ | — | — |
| `books.delete` | ✓ | ✓ | — | — |
| `users.read` | ✓ | — | ✓ | — |
| `users.update` | ✓ | — | — | — |
| `users.roles.manage` | ✓ | — | — | — |
| `roles.read` | ✓ | — | — | — |
| `roles.manage` | ✓ | — | — | — |
| `audit.read` | ✓ | ✓ | ✓ | — |
| `orders.read` | ✓ | — | ✓ | — |
| `library.read` | ✓ | — | ✓ | ✓ |
| `wallet.read` | ✓ | — | ✓ | ✓ |
| `wallet.topup` | ✓ | — | ✓ | ✓ |
| `orders.create` | ✓ | — | ✓ | ✓ |
| `favorites.manage` | ✓ | — | ✓ | ✓ |
| `profile.edit` | ✓ | — | ✓ | ✓ |

> مدیر سیستم و پشتیبان فروش مجوزهای پنل کاربری را هم دارند چون هر حساب
> می‌تواند هم‌زمان خریدار باشد؛ در عمل نقش `member` نیز به آن‌ها داده می‌شود.

---

## ۵. ماتریس تخصیص نقش به کاربران (وضعیت فعلی حساب‌های نمونه)

این جدول از جدول‌های واقعی `users` و `user_roles` در دیتابیس خوانده شده است.
دو حساب آخر با ثبت‌نام در سایت ساخته شده‌اند و خودکار نقش `member` گرفته‌اند.

| کاربر | ایمیل | مدیر سیستم | مدیر محتوا | پشتیبان فروش | کاربر عادی |
|-------|-------|:----------:|:----------:|:------------:|:----------:|
| مدیر کتابخانه | `admin@example.com` | ✓ | — | — | — |
| زهرا احمدی‌فرد | `zahraahmadifard30@gmail.com` | ✓ | — | — | — |
| سارا محمدی | `sara@example.com` | — | — | — | ✓ |
| مهدیه عفیفه | `m95313790@gmail.com` | — | — | — | ✓ |
| رضا کاظمی | `reza@example.com` | — | — | — | ✓ |

> در دیتابیس تازه (seed اولیه) فقط سه حساب اول ساخته می‌شوند؛ `reza@example.com`
> در seed نقش‌های `content_manager` و `support_agent` را دارد. رمز حساب‌های
> نمایشی: `admin12345` برای مدیر و `password123` برای بقیه.
>
> نام نقش «مدیر بخش» در مثال تمرین معادل «مدیر محتوا» (`content_manager`) در این
> پروژه است و «کارشناس» معادل «پشتیبان فروش» (`support_agent`).

---

## ۶. سناریوی تغییر مسئولیت (بدون تغییر کد)

فرض: مدیر محتوا بازنشسته می‌شود و مسئولیتش به همکار جدید می‌رسد.

1. مدیر سیستم در «نقش‌ها و مجوزها» نقش `content_manager` را می‌بیند (بدون ساخت نقش جدید).
2. در «کاربران» روی «نقش‌ها» برای همکار جدید کلیک می‌کند و `content_manager`
   (و در صورت نیاز `member`) را تیک می‌زند:

   ```http
   PUT /api/v1/admin/users/{id_new}/roles
   {"roleKeys": ["content_manager", "member"]}
   ```

3. برای کاربر قبلی همان نقش را برمی‌دارد:

   ```http
   PUT /api/v1/admin/users/{id_old}/roles
   {"roleKeys": ["member"]}
   ```

4. درخواست بعدی کاربر قبلی با همان توکن، از `POST /admin/books` پاسخ `403`
   می‌گیرد و همکار جدید `201`. (تست:
   `test_assigning_roles_changes_api_access`)
5. هر دو تغییر در «تاریخچهٔ فعالیت» با کاربر عامل و جزئیات ثبت می‌شود.

اگر نیاز به مسئولیت تازه باشد (مثلاً «ویرایشگر تخفیف‌ها»)، مدیر سیستم یک نقش
سفارشی با کلید یکتا می‌سازد و مجوزهایش را تیک می‌زند — بدون تغییر کد یا استقرار.

---

## ۷. نکات امنیتی پیاده‌سازی‌شده

- **Default deny:** `permission_keys_for()` فقط مجوزهای نقش‌های فعال را برمی‌گرداند؛
  نبودِ مجوز یعنی `403`.
- **کنترل سمت سرور:** هر مسیر `/admin/*` وابستگی `require_permission` دارد؛ تست‌ها
  مستقیماً API را با توکن کاربر عادی صدا می‌زنند.
- **جلوگیری از دسترسی مستقیم به API:** مخفی‌کردن منو در Vue هیچ اثری بر سرور ندارد؛
  `test_member_has_no_admin_panel_permission` این را می‌سنجد.
- **تاریخچهٔ تغییرات حساس:** `role.created`، `role.updated`،
  `role.permissions.updated`، `role.deleted`، `user.roles.updated`،
  `user.updated`، `book.created/updated/deleted`.
- **محافظت از آخرین مدیر:** حذف نقش `super_admin` از آخرین مدیر فعال `400`
  می‌شود و مدیر نمی‌تواند نقش مدیر سیستم را از خودش بگیرد.
- **وضعیت فعال/غیرفعال:** کاربر غیرفعال حتی با توکن معتبر `401` می‌گیرد؛ نقش
  غیرفعال هیچ مجوزی نمی‌دهد.
- **مجوزهای نقش مدیر سیستم قفل است** تا سامانه به وضعیت بدون مدیر نرسد.

---

## ۸. نگاشت به پیاده‌سازی و تست

| موضوع | فایل |
|-------|------|
| کاتالوگ نقش/مجوز | `backend/app/core/permissions.py` |
| حل مجوز و وابستگی | `backend/app/services/rbac.py` |
| مسیرهای نقش/کاربر/تاریخچه | `backend/app/api/routes/admin.py` |
| تست‌های RBAC | `backend/tests/test_rbac.py` (۱۳ تست) |
| منو و ماتریس در UI | `frontend/src/views/AdminView.vue` |
| بررسی مجوز در کلاینت | `frontend/src/stores/auth.ts`, `frontend/tests/unit/authPermissions.spec.ts` |


---

<a id="test-plan"></a>

# test-plan

> منبع: `docs/test-plan.md`

# برنامه و گزارش تست نرم‌افزار

نسخه: ۱ · آذر ۱۴۰۵ · دامنه: ورود/ثبت‌نام، RBAC، داشبوردها، CRUD کاتالوگ، خرید و مطالعه

---

## ۱. راهبرد

| سطح | ابزار | هدف |
|-----|-------|-----|
| واحد (Backend) | pytest، `tests/unit/` | منطق جست‌وجو و نرمال‌سازی فارسی |
| یکپارچه (Backend) | pytest + httpx `AsyncClient` | مسیرها، اعتبارسنجی، کنترل دسترسی، یکپارچگی داده |
| واحد/کامپوننت (Frontend) | Vitest + @testing-library/vue | رندر منوها، فرم‌ها، حالت‌های خطا/خالی، فراخوانی API |
| End-to-end | Playwright Test (`frontend/e2e/`, ADR-0016) | جریان واقعی مرورگر روی بک‌اند و SQLite جداگانه (`e2e.db`) |
| بررسی دستی | مرورگر | ورود نقش‌های مختلف و مشاهدهٔ منوها |

دادهٔ تست: هر تست بک‌اند یک SQLite موقت می‌سازد و seed کامل را اجرا می‌کند
(`tests/conftest.py`)، بنابراین ۶۲ کتاب، ۳ حساب و ۴ نقش همیشه حاضرند.

---

## ۲. حساب‌های تست

| نقش | ایمیل | رمز |
|-----|-------|-----|
| مدیر سیستم | `admin@example.com` | `admin12345` |
| مدیر محتوا + پشتیبان (دو نقش) | `reza@example.com` | `password123` |
| کاربر عادی | `sara@example.com` | `password123` |

---

## ۳. سناریوهای تست

### ۳.۱ ورود و حساب کاربری
1. ثبت‌نام با ایمیل تکراری → `409`.
2. ورود با رمز نادرست → `401` و پیام فارسی.
3. ورود کاربر غیرفعال → `403`.
4. توکن کاربر غیرفعال‌شده بی‌درنگ بی‌اعتبار می‌شود (`/auth/me` → `401`).
5. پاسخ ورود شامل `roles` و `permissions` است.

### ۳.۲ کنترل دسترسی (ماتریس RBAC)
| سناریو | انتظار | تست |
|--------|--------|-----|
| کاربر عادی → `/admin/stats` | `403` با پیام «مجوز» | `test_member_has_no_admin_panel_permission` |
| کاربر عادی → `/admin/roles` | `403` | همان |
| کاربر عادی → `/admin/audit` | `403` | `test_member_cannot_read_the_audit_log` |
| مدیر محتوا → افزودن کتاب | `201` | `test_permissions_are_separate_from_the_legacy_role_column` |
| مدیر محتوا → نقش‌ها | `403` | همان |
| پشتیبان → مشاهده کاربران | `200` | `test_me_reports_roles_and_permissions` (مجموعهٔ مجوزها) |
| تخصیص نقش → دسترسی تازه | `200` سپس `201` | `test_assigning_roles_changes_api_access` |
| برداشتن نقش → مسدود شدن | `403` | همان |

### ۳.۳ مدیریت نقش‌ها
1. ساخت نقش با کلید یکتا و مجوزها → `201`.
2. کلید تکراری → `409`.
3. مجوز ناشناخته → `422`.
4. ویرایش نام/فعال‌سازی → `200`.
5. جایگزینی مجوزها → `200` و ماتریس تازه.
6. حذف نقش سفارشی بدون کاربر → `204`.
7. حذف نقش سیستمی → `409`.
8. تغییر مجوزهای `super_admin` → `400`.

### ۳.۴ امنیت نقش‌ها
1. حذف نقش `super_admin` از آخرین مدیر فعال → `400`.
2. تلاش مدیر برای گرفتن نقش مدیر سیستم از خودش → `400`.
3. نقش ناشناخته در تخصیص → `422`.
4. هر تغییر در `audit_logs` با عامل، اقدام و جزئیات ثبت می‌شود.

### ۳.۵ کاتالوگ (CRUD)
1. ساخت کتاب: شناسهٔ خودکار، جست‌وجوی عمومی، فهرست فصل‌ها.
2. اعتبارسنجی: عنوان خالی و قیمت منفی → `422`.
3. ویرایش: تغییر عنوان/قیمت و بازسازی متن جست‌وجو.
4. حذف کتاب عادی → `204`؛ حذف کتاب سفارش‌شده → `409`.
5. جست‌وجو و صفحه‌بندی (`pageSize`).

### ۳.۶ خرید و کتابخانه
1. خرید با موجودی کافی → سفارش `paid`، کسر کیف پول، افزودن به کتابخانه.
2. خرید تکراری → `409`.
3. موجودی ناکافی → `400`.
4. شارژ کیف پول و ثبت تراکنش.
5. خواندن کتاب خریداری‌نشده → `403`؛ ذخیرهٔ پیشرفت → `200`.

### ۳.۷ رابط کاربری (Vitest)
- منوی پنل مدیریت: پنج بخش برای مدیر سیستم، دو بخش برای حساب با مجوز محدود.
- بارگذاری نشدن بخش‌های غیرمجاز (فراخوانی API کاربران انجام نمی‌شود).
- جدول نقش‌ها، ویرایش ماتریس، تخصیص چند نقش، جدول تاریخچه.
- فرم کتاب: ایجاد، ویرایش، حذف با تأیید.
- پنل کاربر: فیلتر منو بر اساس مجوز، بارگذاری/خطای API.
- ورود: هدایت نقش‌محور (`/admin` یا `/dashboard`).
- ذخیرهٔ نشست: `can()`، `isAdmin`، سازگاری نشست‌های قدیمی.

### ۳.۸ End-to-end (Playwright) — پیاده‌سازی‌شده

اجرا با `cd frontend && npm run e2e` (ADR-0016). این فرمان خودش بک‌اند را روی پورت
۸۰۰۱ با دیتابیس موقت `backend/e2e.db` و فرانت را روی پورت ۵۱۷۵ با
`VITE_API_URL` به همان بک‌اند بالا می‌آورد؛ `dev.db` و سرورهای ۸۰۰۰/۵۱۷۴ دست‌نخورده
می‌مانند. مرورگر پیش‌فرض Chrome نصب‌شدهٔ سیستم است (`E2E_CHANNEL=msedge` یا
`E2E_BROWSER=chromium` قابل تغییر است).

| فایل | پوشش | تست‌ها |
|------|------|--------|
| `e2e/auth.spec.ts` | ورود نقش‌محور، منوی هر نقش، هدایت کاربر عادی از `/admin`، رمز نادرست، خروج، ثبت‌نام | ۶ |
| `e2e/rbac-api.spec.ts` | `403` مستقیم API برای کاربر عادی، مرزهای مدیر محتوا/پشتیبان، اعطا و پس‌گرفتن نقش با همان توکن، محافظت از آخرین مدیر، قفل نقش سیستمی | ۵ |
| `e2e/admin-staff.spec.ts` | ساخت/جست‌وجو/ویرایش/حذف کتاب، نمایش در کاتالوگ عمومی، تخصیص و برداشتن نقش، ثبت در تاریخچه، ساخت/ویرایش/حذف نقش سفارشی | ۳ |
| `e2e/member-panel.spec.ts` | بخش‌های پنل کاربری، کتابخانه، شارژ کیف پول، سفارش‌ها و حساب | ۱ |

سناریوهای اصلی:

```gherkin
Scenario: member cannot reach the admin console
  Given a member signs in
  Then they land on /dashboard
  When they open /admin directly
  Then they are redirected to /dashboard

Scenario: content manager edits a book
  Given reza signs in
  Then the sidebar shows نمای کلی، کتابها، تاریخچه
  When they create a book
  Then it appears in the public catalog

Scenario: super admin delegates content management
  Given an administrator opens کاربران
  When they grant مدیر محتوا to a member
  Then that member can create a book on their next request
  And the audit trail shows the change
```

---

## ۴. نتایج اجرا (۲۹ نوامبر ۲۰۲۶ — به‌روزرسانی ۲۰ دسامبر ۲۰۲۶)

| فرمان | نتیجه |
|-------|-------|
| `cd backend && py -m pytest -q` | **۷۷ تست سبز** (شامل ۱۳ تست RBAC) |
| `cd backend && py -m ruff check .` | **All checks passed** |
| `cd frontend && npx vitest run` | **۱۱۳ تست در ۲۱ فایل، همه سبز** |
| `cd frontend && npm run typecheck` | سبز |
| `cd frontend && npm run build` | موفق (Vite build) |
| `cd frontend && npm run e2e` | **۱۵ تست Playwright در ۴ فایل، همه سبز** (۲۰ دسامبر ۲۰۲۶، ۲۵ ثانیه؛ Chrome سیستم) |
| بررسی دستی مرورگر | ورود سه نقش، منوهای متفاوت، ساخت/ویرایش کتاب، تخصیص نقش و دیدن تاریخچه |

آنچه **اجرا نشد** و در تحویل باید شفاف باشد:
- تست بار/عملکرد و Lint فرانت‌اند (eslint در پروژه تعریف نشده).
- بررسی مرورگر واقعی برای همهٔ اندازه‌های صفحه (E2E فقط میزکار Chrome است).
- دانلود مرورگر Playwright در این شبکه با خطای ۴۰۳ مسدود است؛ به همین دلیل E2E از
  Chrome نصب‌شدهٔ سیستم استفاده می‌کند (ADR-0016).

---

## ۵. معیار پذیرش تست

1. هیچ تستی skip یا `xfail` نیست.
2. هر مجوز جدید باید حداقل یک تست `403` برای نقش بدون مجوز و یک تست `200`
   برای نقش دارای مجوز داشته باشد.
3. هر تغییر در `docs/role-permission-matrix.md` باید با تست متناظر هم‌راستا باشد.
4. قبل از merge، هر سه فرمان `pytest`، `vitest`، `typecheck` باید سبز باشند.


---

<a id="sad"></a>

# sad

> منبع: `docs/architecture/SAD.md`

# Software Architecture Document (SAD)
# Digital Library Platform

Version: 1.1
Last Updated: 2026-11-22
Status: Accepted

This document is the high-level architectural reference. Detailed decisions
are recorded in docs/adr/. Any change must first be justified by an ADR.

---

## 1. Goals and Scope

### 1.1 System Goal
A digital library platform supporting browsing, search, purchase/loan, online
reading, and content administration.

### 1.2 Out of Scope (v1)
- Real payment gateway (simulated wallet only)
- Native mobile apps
- ML recommendations
- Advanced DRM

### 1.3 Roles
| Role | Access |
|------|--------|
| Guest | Browse, search, view details |
| User | Purchase, personal library, progress |
| Publisher | Upload books, view own sales |
| Admin | Manage users, books, categories, reports |

---

## 2. Architectural Principles

1. Test-First Always
2. Layer Separation
3. Database Portability
4. Contract-First (OpenAPI)
5. Stateless API
6. Fail Fast, Fail Loud
7. Traceability (Decision to ADR to SPEC to Test)

---

## 3. High-Level Architecture

Client (Vue.js 3 SPA)
        | HTTPS / JSON
        v
FastAPI (Routers -> Service -> Repository)
        |
        +--> Auth (JWT)
        +--> Storage (Local FS in v1, S3 later)
        +--> Database (PostgreSQL prod / SQLite dev)

### 3.1 Backend Layers
| Layer | Responsibility | Allowed Deps |
|-------|----------------|--------------|
| API (Routers) | HTTP, validation, response | Service, Schemas |
| Service | Business logic, transactions | Repository, Models |
| Repository | Data access, SQLAlchemy | Models, Session |
| Models | ORM entities | - |
| Core | Config, security, shared deps | - |

Golden Rule: Routers never access Repositories directly. Services never
depend on HTTP.

### 3.2 Frontend Layers
| Layer | Responsibility | Tooling |
|-------|----------------|---------|
| Views | Routed pages | Vue Router |
| Components | Reusable UI | script setup |
| Stores | Global state | Pinia |
| Composables | Reusable logic | Composition API |
| Services | Backend communication | Axios |

---

## 4. Database Strategy

### 4.1 Decision
Application code never depends on a specific engine. Differences hidden in
Repository layer. Recorded in ADR-0002-database-portability.md.

### 4.2 Environments
| Env | Engine | Driver |
|-----|--------|--------|
| Development | SQLite (file) | aiosqlite |
| Test | SQLite (in-memory) | aiosqlite |
| CI | SQLite (in-memory) | aiosqlite |
| Staging | PostgreSQL 16 | asyncpg |
| Production | PostgreSQL 16 | asyncpg |

### 4.3 Compatibility Rules
1. Only SQLAlchemy ORM/Core. Raw SQL requires ADR.
2. Avoid PG-specific features in shared code (JSONB, ARRAY, tsvector, partial
   indexes, GIN/GiST) unless behind a dialect-guarded Repository.
3. Portable types: String, Integer, DateTime, Boolean, Text, Numeric, JSON.
4. Enums stored as String (not native ENUM).
5. UTC timestamps only (DateTime(timezone=True)).
6. PK: UUID (String(36)) or Integer autoincrement. No BIGSERIAL.
7. No reliance on SERIAL behavior.
8. FTS: LIKE in dev, tsvector in prod behind a dedicated Repository interface.

### 4.4 Data Access Interface

from abc import ABC, abstractmethod

class AbstractRepository[T](ABC):
    @abstractmethod
    async def get(self, id: str) -> T | None: ...
    @abstractmethod
    async def list(self, **filters) -> list[T]: ...
    @abstractmethod
    async def add(self, entity: T) -> T: ...
    @abstractmethod
    async def delete(self, id: str) -> bool: ...

Services depend only on the interface. For FTS, separate
PostgresBookSearchRepository and SqliteBookSearchRepository can be provided
and selected via Dependency Injection.

### 4.5 Connection Configuration

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    class Config:
        env_file = ".env"

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

### 4.6 Migrations
- Alembic for both engines.
- Use op.batch_alter_table() for SQLite.
- Guard PG-specific features with: if bind.dialect.name == "postgresql":

### 4.7 Test Database

@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_sessionmaker(engine)() as session:
        yield session

---

## 5. API Design

- RESTful JSON
- Versioning: /api/v1/...
- OpenAPI contract at /api/v1/openapi.json, Swagger UI at /docs
- Shared contract: frontend generates types from OpenAPI via openapi-typescript
- Uniform response envelope:
    Success: { "data": ..., "meta": { "page": 1, "total": 120 } }
    Error:   { "error": { "code": ..., "message": ..., "details": {} } }
- JWT access 15 min + Refresh 7 days, HS256
- RBAC enforced in Service layer, not Routers

---

## 6. Domain Model (Overview)

User --+--< LibraryEntry >-- Book --< BookCategory >-- Category
       |                       |
       +--< ReadingProgress ---+
       +--< Order >-- OrderItem -- Book
       +--< Review >-- Book
       +--< Wallet >-- WalletTransaction
       +--< PublisherProfile
       +--< Favorite >-- Book

| Entity | Key Fields |
|--------|------------|
| User | id, email, password_hash, role, status, created_at |
| Book | id, title, author_id, type, translator, toc, description, cover_url, file_url, sample_url, audio_url, price, status |
| Category | id, name, slug |
| LibraryEntry | user_id, book_id, type, expires_at |
| ReadingProgress | user_id, book_id, position, updated_at |
| Order | id, user_id, total, status, created_at |
| Review | user_id, book_id, rating, comment, status |
| Wallet | user_id, balance |
| WalletTransaction | wallet_id, amount, type, reference, created_at |
| PublisherProfile | user_id, display_name, logo_url, bio, contact |
| Favorite | user_id, book_id |
| DiscountCode | code, scope, percent, expires_at, max_uses |
| HomeSection | slug, title, ordering, items |

---

## 7. Security

| Topic | Decision |
|-------|----------|
| Password | argon2 via passlib |
| JWT | HS256, python-jose |
| CORS | Explicit allow-list of frontend origins |
| Validation | Pydantic v2 strict on sensitive schemas |
| Rate limiting | slowapi on auth endpoints |
| Files | Local FS in v1; S3/MinIO with presigned URLs later |
| Secrets | env only; .env in .gitignore |
| SQLi | ORM/bind parameters only |
| XSS | DOMPurify for user content on frontend |

---

## 8. Performance and Caching

### 8.1 Baseline
- Pagination mandatory on all list endpoints (page, size, max 100)
- Async I/O on all critical paths
- CDN for static assets and cover images
- N+1 prevention via selectinload
- Required indexes: books(title), books(author_id),
  library_entries(user_id), reading_progress(user_id)

### 8.2 Caching (No Redis in v1)
No Redis in v1. Rationale in ADR-0004-no-redis-in-v1.md.
Use cachetools.TTLCache per worker for low-churn, high-read data (category
tree, book cover metadata). Cache is per-worker; acceptable for v1.
Invalidation is explicit on write operations in the Service layer.
If horizontal scaling needs cross-process consistency, an ADR is required to
introduce a distributed cache and replace the in-process cache behind the
same interface.

from cachetools import TTLCache

class InProcessCache:
    def __init__(self, maxsize=1024, ttl=60):
        self._store = TTLCache(maxsize=maxsize, ttl=ttl)
    def get(self, key): return self._store.get(key)
    def set(self, key, value): self._store[key] = value
    def invalidate(self, key): self._store.pop(key, None)

---

## 9. Observability

- Structured JSON logs via structlog; correlation-id in every request
- Health endpoints: /health/live, /health/ready
- Metrics: Prometheus optional, requires ADR
- Error tracking: Sentry optional, requires ADR

---

## 10. Deployment (Bare-Metal, No Docker)

Topology:

Browser --HTTPS--> Nginx --+-- /          -> Vue static build (frontend/dist)
                           +-- /api/*     -> FastAPI (systemd + uvicorn)

FastAPI --> PostgreSQL 16 (native, asyncpg)
        --> Local filesystem (uploads/ in v1)
        --> In-process cache (per worker)

No Docker. No containers. All services run as native processes on the host.
Nginx serves the Vue build and proxies /api/* to the FastAPI process.
systemd manages the FastAPI process (start, restart, logs).
PostgreSQL installed natively on the host.
File storage in v1: local filesystem at /var/lib/library/uploads, served via
a controlled endpoint or Nginx with signed access. The StorageBackend
interface abstracts this so S3/MinIO can replace it later.

### 10.1 systemd unit (FastAPI)

[Unit]
Description=Library API (FastAPI)
After=network.target postgresql.service

[Service]
Type=simple
User=library
Group=library
WorkingDirectory=/opt/library/backend
EnvironmentFile=/etc/library/api.env
ExecStart=/opt/library/backend/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target

### 10.2 Nginx site

server {
    listen 80;
    server_name library.example.com;
    root /opt/library/frontend/dist;
    index index.html;
    location / { try_files $uri $uri/ /index.html; }
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    location /uploads/ {
        alias /var/lib/library/uploads/;
        internal;
    }
}

### 10.3 Environment Matrix

| Component | Development | Production |
|-----------|-------------|------------|
| Backend | uvicorn --reload (manual) | systemd + uvicorn --workers N |
| Frontend | npm run dev (Vite) | Static build served by Nginx |
| Database | SQLite file | PostgreSQL 16 native |
| File storage | Local uploads/ | Local uploads/ (S3 later via interface) |
| Cache | Disabled or in-process | In-process |

### 10.4 CI/CD (No Containers)

CI: GitHub Actions with actions/setup-python and actions/setup-node.
  - Python lint (ruff), tests (pytest with SQLite in-memory)
  - Optional job: PostgreSQL via native runner service for @pytest.mark.postgres
  - Frontend: npm run lint, npm run test:unit, npm run build
CD: Rsync/SSH deploy of built artifacts and backend code to the host, then:
  - alembic upgrade head
  - systemctl restart library-api
  - nginx -s reload (only when Nginx config changed)

### 10.5 Configuration
All config via environment variables loaded from /etc/library/api.env in
production (never committed). .env used only for local development and
listed in .gitignore.

---

## 11. Traceability Map

| Capability | Layers Involved | SPEC | Related ADRs |
|------------|-----------------|------|--------------|
| Authentication | Auth API, Service, JWT | specs/FEAT-001-auth | ADR-0005-auth-strategy (to write) |
| Book Catalog | Books API, Repository, FTS | specs/FEAT-004-search | ADR-0006-search-strategy (to write) |
| Personal Library | Library API, Service | specs/FEAT-008-library | - |
| Reading Progress | Reading API, Repository | specs/FEAT-019-progress | - |
| Admin Panel | Admin API, RBAC | specs/FEAT-012-admin-users | ADR-0007-rbac (to write) |
| Publisher Flow | Publisher API, Service | specs/FEAT-007-publisher-upload | - |
| Wallet | Wallet API, Service | specs/FEAT-009-wallet | ADR-0010-book-types-and-wallet |

---

## 12. Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| SQLite vs PostgreSQL behavior drift | Production-only bugs | PostgreSQL integration tests in CI; §4.3 rules |
| Full-Text Search incompatibility | Weak search in dev | Separate interface; LIKE in dev, tsvector in prod |
| API/Frontend contract drift | Integration bugs | Generate types from OpenAPI in CI |
| Slow initial TDD onboarding | Early velocity drop | Start with a small feature (FEAT-001) to settle patterns |
| In-process cache inconsistency across workers | Stale reads on multi-worker | Small worker count in v1; explicit invalidation; Redis deferred via ADR |
| Single-host deployment limit | Vertical scaling only | Acceptable for v1; scale-out requires an ADR |

---

## 13. Open ADRs to be Written

- ADR-0001: Use Vue.js 3 + FastAPI with Mandatory TDD (written)
- ADR-0002: Database Portability (written)
- ADR-0003: No-Container Deployment (written)
- ADR-0004: No Redis in v1 (written)
- ADR-0005: Auth Strategy (JWT + Refresh)
- ADR-0006: Search Strategy (Portable FTS)
- ADR-0007: RBAC Model
- ADR-0008: Storage Abstraction (Local now, S3 later)
- ADR-0009: Error Response Contract
- ADR-0010: Book Types and Wallet (written)

---

## 14. Glossary

| Term | Meaning |
|------|---------|
| TDD | Test-Driven Development |
| ADR | Architecture Decision Record |
| SDD | Spec-Driven Development |
| SAD | Software Architecture Document (this document) |
| RBAC | Role-Based Access Control |
| FTS | Full-Text Search |
| DTO | Data Transfer Object (Pydantic Schema) |

---

---END OF SAD---

Version 1.1 - Any change must first be recorded in an ADR, then this document
is updated.


---

<a id="task-list"></a>

# task-list

> منبع: `Task-List.md`

# Task-List.md — Feature Development Gate

> Rule: No implementation code may be written for a feature until its row
> shows SPEC.md and PLAN.md as done. Update this file before starting work
> on any new feature.

## Status Legend

| Symbol | Meaning |
|--------|---------|
| TODO | Not started |
| WIP | In progress |
| DONE | Complete / Approved |
| BLOCKED | Blocked |

---

## Feature Tracker

| ID | Feature | Priority | SPEC.md | PLAN.md | ADR | Tests | Impl | Status |
|----|---------|----------|---------|---------|-----|-------|------|--------|
| FEAT-001 | Authentication & Registration | P0 | DONE | DONE | ADR-0013 | DONE | DONE (v1 access token) | Done (v1) |
| FEAT-002 | Categories & Tags | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-003 | Home Page & Curated Sections | P1 | DONE | DONE | — | DONE | DONE (frontend + `/home` API) | Done |
| FEAT-004 | Book Search & Filtering | P0 | DONE | DONE | — | DONE | DONE (frontend + search API) | Done |
| FEAT-005 | Book Detail Page | P0 | DONE | DONE | — | DONE | DONE (frontend + detail API) | Done |
| FEAT-006 | Book Catalog Admin CRUD | P0 | DONE | DONE | ADR-0014 | DONE | DONE (admin API + console) | Done |
| FEAT-007 | Publisher Book Upload | P0 | TODO | TODO | TODO | TODO | TODO | Not started |
| FEAT-008 | Personal Library & Favorites | P0 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-009 | Wallet (simulated) | P0 | DONE | DONE | ADR-0010 | DONE | DONE | Done |
| FEAT-010 | Purchase Flow | P0 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-011 | Reviews & Ratings | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-012 | User Management (Admin) | P1 | DONE | DONE | ADR-0014 | DONE | DONE (list, role, block) | Done |
| FEAT-013 | Book Approval Workflow | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-014 | Discount Codes | P2 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-015 | Content Moderation | P2 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-016 | Reports & Analytics | P2 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-017 | Publisher Profile | P1 | TODO | TODO | — | TODO | TODO | Not started |
| FEAT-018 | Reading Experience | P1 | DONE | DONE | ADR-0012 | DONE | DONE (text-only reader) | Done |
| FEAT-019 | Reading Progress Tracking | P2 | TODO | TODO | — | DONE | WIP (manual save) | WIP |
| FEAT-020 | Frontend: Login Page (Vue 3) | P0 | DONE | DONE | ADR-0011 | DONE | DONE | Done |
| FEAT-021 | Site-wide Light/Dark Theme Toggle | P1 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-022 | User Dashboard (پنل کاربری) | P1 | DONE | DONE | — | DONE | DONE (frontend) | Done (frontend) |
| FEAT-023 | About & Contact Pages | P2 | DONE | DONE | — | DONE | DONE (frontend) | Done (frontend) |
| FEAT-024 | Site Navigation Menu | P1 | DONE | DONE | — | DONE | DONE (frontend) | Done (frontend) |
| FEAT-025 | Runtime API Client & Token Session | P0 | DONE | DONE | ADR-0013 | DONE | DONE | Done |
| FEAT-026 | Home Panel, Split Dashboards & Ketabrah Catalog | P1 | DONE | DONE | — | DONE | DONE | Done |
| FEAT-027 | RBAC Dashboards, Roles & Permissions | P0 | DONE | DONE | ADR-0015 | DONE | DONE (roles, matrix, audit, guards) | Done |
| FEAT-028 | End-to-End Browser Tests (Playwright) | P0 | DONE (test-plan §۳.۸) | DONE (test-plan §۳.۸) | ADR-0016 | DONE (frontend/e2e) | DONE | Done |

---

## SPEC.md Template

# SPEC.md — FEAT-XXX: Feature Name

## User Story
As a [role], I want [action], so that [benefit].

## Acceptance Criteria
1. AC-1: Testable statement
2. AC-2: Testable statement

## Out of Scope
- Excluded behavior

## Non-Functional Requirements
- Performance, Security, Accessibility

## Open Questions
- Question to resolve before planning

---

## PLAN.md Template

# PLAN.md — FEAT-XXX: Feature Name

## Backend Design
Endpoints, schemas, database changes, service logic.

## Frontend Design
Components, state (Pinia), API calls, routing.

## Test Plan (TDD)
Tests to write BEFORE implementation.

## Migration/Deployment Notes

## Risks & Mitigations

---

## Change Log

| Date | Change |
|------|--------|
| 2026-11-24 | FEAT-020 implemented with TDD (11 Vitest tests, all green). Vue 3 + Vite frontend scaffolded under `frontend/`; ADR-0011 records the toolchain and Vazirmatn dependency. |

| 2026-11-24 | FEAT-003 frontend slice: public home page, four curated sections (REQ-GEN-01), book cards with Toman/fa-IR prices, `/books/:id` stub; 12 new tests. Admin curation of sections (REQ-ADM-13) remains open. |

| 2026-11-24 | FEAT-004 frontend slice: header search, `/search` page with type/price/subject filters, Persian letter/ZWNJ normalization, `publisher` added to the `Book` type; 17 new tests. Backend search API remains open. |

| 2026-11-24 | FEAT-021: theme toggle extracted to `ThemeToggle.vue`, added to the public header (home/search/book detail) with the auth shell keeping its floating placement; 3 new tests. |

| 2026-11-24 | FEAT-005: book detail page (rating, price, sample toggle, TOC, reviews, breadcrumb, not-found) + `reviews.ts`; `Book` gains translator/description/toc/sample/rating/ratingCount; 9 new tests. |

| 2026-11-28 | FEAT-022: user dashboard (`/dashboard`) with overview counters, library reading progress, favorites, wallet, orders and account sections; `data/account.ts` is the mock boundary; `/library` now redirects and a successful login lands on the dashboard. 8 new frontend tests. |

| 2026-11-28 | FEAT-023: `/about` and `/contact` pages with story, values, statistics strip, validated contact form and support channels. 7 new frontend tests. |

| 2026-11-28 | FEAT-024: header «منوی اصلی» with a category dropdown and «پنل من», footer sitemap, quick links on every public page. 4 new frontend tests. |

| 2026-11-28 | ADR-0012: the catalog is text-only. `BookKind`, the `kind` field, the kind filter and every audiobook reference were removed (product decision: Ketabrah-like site without audiobooks). |

| 2026-11-28 | FEAT-003 revision 2 (visual): landing page is the home page with a generated hero illustration, eyebrow, calls to action and catalog counters; cards and the detail page now use `BookCover.vue` (category palette, spine, deterministic pattern) instead of a letter placeholder; browser title changed from «ورود به حساب» to «خانه»; 3 new tests. |

| 2026-11-28 | FEAT-001 v1: FastAPI auth (`/auth/register`, `/auth/login`, `/auth/me`) with argon2id hashing and HS256 access tokens, camel-case schemas, `/api/v1` prefix and CORS for the Vite dev server. 8 pytest tests. Refresh tokens, publisher sign-up and rate limiting are recorded as deferred in SPEC revision 2. |

| 2026-11-28 | FEAT-006 read API: SQLite/SQLAlchemy async models (`users`, `wallets`, `books`, `favorites`, `library_items`, `orders`, `order_items`), Persian-normalized `search_text`, `/books`, `/books/{id}`, `/home`, `/categories` and an idempotent 12-book seed. 18 pytest tests. |

| 2026-11-28 | FEAT-008: `/me/library`, `/me/favorites` (list/add/remove), reading progress and `/me/books/{id}/content`; the dashboard now loads library, favorites, wallet and orders from the API and `data/account.ts` was deleted. 9 pytest tests. |

| 2026-11-28 | FEAT-009 + FEAT-010: wallet balance and transaction history, top-up form, and a wallet-paid purchase flow (server-side discounted total, ownership guard, single transaction, order history). |

| 2026-11-28 | FEAT-018: `/read/:id` reading page with font-size and line-height controls, progress saving and a locked-book state; dashboard rows link to the reader. 4 Vitest tests. |

| 2026-11-29 | FEAT-006 + FEAT-012: admin console (`/admin`) with overview counters, book CRUD (id generation, recomputed Persian search text, 409 for books inside orders) and user management (list with activity counts, role change, block/activate, self-lock protection). Admin-only routes guarded by server-side `get_current_admin`; ADR-0014 records the decision. 16 pytest + 9 Vitest tests. |

| 2026-11-29 | FEAT-012 revision 2 (visual): the admin console gets a dark right-hand panel like the reference dashboard — brand header, grouped menu («مدیریت کتابخانه» with book/user counters as badges, «حساب» with «پنل من» and «بازگشت به سایت»), accent-bar active state and a footer chip with the administrator and a sign-out button. Styles live in `assets/admin.css`; `.dash-sidebar` (FEAT-022) is unchanged. 3 new Vitest tests (96 total). |

| 2026-11-28 | FEAT-025: typed `api/client.ts` (bearer token, Persian errors, offline catalog fallback), `api/auth|catalog|account`, API-backed session store with `restore()`, `/dashboard` and `/read/:id` route guard, and the header account menu. ADR-0013 records the decisions; the frontend suite is now 84 tests. |

| 2026-11-29 | FEAT-026: role-aware landing (readers in `/dashboard`, admins in `/admin`), a shared dark `PanelShell` used by both dashboards, and 50 Ketabrah titles (`kb01`–`kb50`) seeded beside the 12 classics; the home page caps curated rows and adds a full-catalog grid. |

| 2026-11-29 | FEAT-026: every cover now paints original abstract artwork per subject (`frontend/src/assets/covers/`), generated for this project behind the typographic title and a dark readability gradient; no external cover files are copied. |

| 2026-11-29 | FEAT-027: roles, permissions, `role_permissions`, `user_roles` and `audit_logs` tables; the permission catalog lives in `app/core/permissions.py` and is mirrored on seed. Every admin endpoint is guarded by `require_permission`, the console gains «نقش‌ها و مجوزها» and «تاریخچهٔ فعالیت», users can hold several roles, and the last active super administrator cannot be demoted. 13 new pytest tests (77 total) and 4 new Vitest tests (113 total). |

| 2026-11-29 | FEAT-027 docs: `docs/dashboard-specification.md`, `docs/user-journey.md`, `docs/role-permission-matrix.md`, `DATABASE-DESIGN.md` and `docs/test-plan.md` describe roles, menus, page states, journeys (Mermaid), the 13-table schema with ERD and the test scenarios; ADR-0015 records the RBAC decision. |

Last updated: 2026-11-29


---

<a id="requirements-trace"></a>

# requirements-trace

> منبع: `docs/REQUIREMENTS-TRACE.md`

# Requirements Traceability Matrix

Project: Digital Library Platform
Source: Software Requirements Document (Persian, 1405-09)
Version: 1.0
Purpose: Map every requirement to a concrete feature (FEAT-XXX).

---

## 1. Roles

| Role (source) | System role |
|---------------|-------------|
| کاربر عادی | user |
| ناشر / نویسنده | publisher |
| ادمین | admin |
| (implicit) | guest |

---

## 2. General Site Features

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-GEN-01 | Home page sections: New, Bestsellers, Discounted, Special Offers | FEAT-003 |
| REQ-GEN-02 | Subject categories: Novel, Psychology, Science, Kids, Magazines | FEAT-002 |
| REQ-GEN-03 | Search by book title, author name, publisher name | FEAT-004 |
| REQ-GEN-04 | Filter by type (text/audio), price (free/paid), subject | FEAT-004 |
| REQ-GEN-05 | Book detail page: title, author, translator, publisher, price, rating, intro, TOC, sample | FEAT-005 |
| REQ-GEN-06 | View other users reviews per book | FEAT-005, FEAT-011 |

---

## 3. Regular User Features

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-USR-01 | Buy text book via wallet or payment gateway | FEAT-009, FEAT-010 |
| REQ-USR-02 | Purchased books stored in My Library | FEAT-008 |
| REQ-USR-03 | Favorite (bookmark) books | FEAT-008 |
| REQ-USR-04 | Submit review and rating for purchased books | FEAT-011 |

---

## 4. Admin Panel Features

### 4.1 User Management

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-ADM-01 | List users (user, publisher, admin) | FEAT-012 |
| REQ-ADM-02 | Create, edit, delete users | FEAT-012 |
| REQ-ADM-03 | Block or activate user accounts | FEAT-012 |
| REQ-ADM-04 | Change user role | FEAT-012 |
| REQ-ADM-05 | Reset user password | FEAT-012 |

### 4.2 Book Management

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-ADM-06 | Add, edit, delete books | FEAT-006 |
| REQ-ADM-07 | Change book price | FEAT-006 |
| REQ-ADM-08 | Approve or reject publisher-submitted books | FEAT-013 |
| REQ-ADM-09 | Manage categories and tags | FEAT-002 |
| REQ-ADM-10 | Manage free samples (previews) | FEAT-006 |

### 4.3 Discount and Marketing

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-ADM-11 | Create and manage discount codes | FEAT-014 |
| REQ-ADM-12 | Public or user-specific discounts | FEAT-014 |
| REQ-ADM-13 | Manage home page sections (featured, offers) | FEAT-003 |

### 4.4 Reviews and Content Moderation

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-ADM-14 | View and manage user reviews | FEAT-015 |
| REQ-ADM-15 | Delete or approve inappropriate reviews | FEAT-015 |

### 4.5 Reports

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-ADM-16 | Sales and user statistics reports | FEAT-016 |

---

## 5. Publisher / Author Features

### 5.1 Account and Profile

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-PUB-01 | Register as publisher or author | FEAT-001 |
| REQ-PUB-02 | Complete publisher profile (name, logo, intro, contact) | FEAT-017 |
| REQ-PUB-03 | Edit profile information | FEAT-017 |

### 5.2 Work Management

| Req ID | Requirement | FEAT |
|--------|-------------|------|
| REQ-PUB-04 | Upload new book (text or audio) | FEAT-007 |
| REQ-PUB-05 | Edit book info (title, intro, TOC, price) | FEAT-007 |
| REQ-PUB-06 | Delete or deactivate book | FEAT-007 |
| REQ-PUB-07 | Set price and apply discounts | FEAT-007, FEAT-014 |
| REQ-PUB-08 | View reviews and ratings for own works | FEAT-015 |

---

## 6. Feature Registry

| FEAT ID | Feature Name | Primary Roles | Depends On | Priority |
|---------|--------------|---------------|------------|----------|
| FEAT-001 | Authentication and Registration | all | — | P0 |
| FEAT-002 | Categories and Tags Management | admin | FEAT-001 | P1 |
| FEAT-003 | Home Page and Curated Sections | guest, user | FEAT-002 | P1 |
| FEAT-004 | Book Search and Filtering | guest, user | FEAT-002 | P0 |
| FEAT-005 | Book Detail Page | guest, user | FEAT-002, FEAT-011 | P0 |
| FEAT-006 | Book Catalog Admin CRUD | admin | FEAT-002 | P0 |
| FEAT-007 | Publisher Book Upload and Management | publisher | FEAT-001, FEAT-002 | P0 |
| FEAT-008 | Personal Library and Favorites | user | FEAT-001, FEAT-006 | P0 |
| FEAT-009 | Wallet (simulated) | user | FEAT-001 | P0 |
| FEAT-010 | Purchase Flow (wallet-based) | user | FEAT-008, FEAT-009 | P0 |
| FEAT-011 | Reviews and Ratings | user, admin | FEAT-001, FEAT-006, FEAT-010 | P1 |
| FEAT-012 | User Management (admin) | admin | FEAT-001 | P1 |
| FEAT-013 | Book Approval Workflow | admin, publisher | FEAT-007 | P1 |
| FEAT-014 | Discount Codes | admin, publisher | FEAT-006 | P2 |
| FEAT-015 | Content Moderation (reviews) | admin | FEAT-011 | P2 |
| FEAT-016 | Reports and Analytics | admin | FEAT-010 | P2 |
| FEAT-017 | Publisher Profile | publisher | FEAT-001 | P1 |
| FEAT-018 | Reading Experience (text/audio) | user | FEAT-010 | P1 |
| FEAT-019 | Reading Progress Tracking | user | FEAT-018 | P2 |

---

## 7. Domain Model Delta (vs SAD)

| Entity | Change | Reason | Req IDs |
|--------|--------|--------|---------|
| Book | Add type, translator, toc, sample_url, status | Detail page, approval, samples | REQ-GEN-04, REQ-GEN-05, REQ-ADM-08 |
| User | Add status (active/blocked/pending) | Account management | REQ-ADM-03, REQ-PUB-01 |
| Wallet | New: user_id, balance | Wallet purchase | REQ-USR-01 |
| WalletTransaction | New: wallet_id, amount, type, reference | Audit trail | REQ-USR-01 |
| Favorite | New: user_id, book_id | Bookmarking | REQ-USR-03 |
| PublisherProfile | New: user_id, display_name, logo_url, bio, contact | Publisher onboarding | REQ-PUB-02 |
| DiscountCode | New: code, scope, percent, expires_at, max_uses | Discounts | REQ-ADM-11, REQ-ADM-12 |
| HomeSection | New: slug, title, ordering, items | Curated home | REQ-GEN-01, REQ-ADM-13 |
| Review | Add status (pending/approved/rejected) | Moderation | REQ-ADM-15 |

---

## 8. Out of Scope for v1

- Real payment gateway (wallet only)
- Recommendation engine
- DRM for EPUB/PDF
- Mobile apps
- Email/SMS notifications
- Multi-language UI

---

## 9. How to Use This Document

1. When starting any feature, confirm its FEAT-ID exists in Section 6.
2. When writing SPEC.md, reference the relevant REQ IDs from this file.
3. If a new requirement appears, first add a row here, then create the
   feature entry in Task-List.md, then write SPEC.md.
4. If a feature is dropped or deferred, mark it - never silently delete rows.

---

Last updated: 2026-11-22


---

<a id="agents"></a>

# agents

> منبع: `AGENTS.md`

# AGENTS.md — Digital Library Platform

> This file governs how AI coding agents and human developers interact with this repository.
> Every architectural decision must be traceable. Every feature must be specced before it is built.

---

## 1. Project Identity

What we are building: A professional digital library management platform
(similar to Ketabrah.com) where users can browse, search, read, and manage
digital books.

Technology Stack (non-negotiable unless an ADR supersedes it):

- Frontend: Vue.js 3 (Composition API, script setup), Vue Router, Pinia, Vitest
- Frontend tooling: Vite, TypeScript strict, vue-tsc, @testing-library/vue,
  jsdom; Vazirmatn bundled from npm (ADR-0011). Dev server on
  http://127.0.0.1:5174.
- Backend: FastAPI (Python 3.11+), SQLAlchemy 2.0 (async), Pydantic v2, pytest
- Database: PostgreSQL (production), SQLite (test and development only)
- Development Methodology: Test-Driven Development (TDD) — Red → Green → Refactor
- Documentation Discipline: Spec-Driven Development (SDD) with mandatory
  SPEC.md and PLAN.md per feature; ADR for every architectural decision

UI design reference (read-only): `D:\auction-shop-dev` (React 19 + Tailwind 4).
Behaviour is ported to Vue 3; its code and files are never edited or copied.

Source requirements: `srs.md` (Persian SRS, آذر ۱۴۰۵) is the authoritative
product scope. `docs/REQUIREMENTS-TRACE.md` maps its requirement IDs to the
FEAT- IDs used by `Task-List.md`, SPECs and ADRs.

Catalog scope: text books only. Audiobooks are out of scope for this milestone
and `Book` has no kind field (ADR-0012).

---

## 2. Directory Structure (canonical)

D:\ES-project\
├── AGENTS.md
├── Task-List.md
├── README.md
├── .gitignore
├── docs\
│   ├── REQUIREMENTS-TRACE.md
│   ├── architecture\
│   │   ├── README.md
│   │   └── SAD.md
│   └── adr\
│       ├── README.md
│       ├── 0001-use-vue-fastapi-tdd.md
│       ├── 0002-database-portability.md
│       ├── 0003-no-container-deployment.md
│       ├── 0004-no-redis-in-v1.md
│       ├── 0010-book-types-and-wallet.md
│       ├── 0011-vue-frontend-toolchain.md
│       ├── 0012-text-only-catalog.md
│       └── 0013-runtime-api-and-token-auth.md
├── specs\
│   └── README.md
├── backend\
│   ├── pyproject.toml
│   ├── .env.example
│   ├── app\
│   │   ├── __init__.py
│   │   ├── main.py          (lifespan: schema + seed, CORS, routers)
│   │   ├── models.py        (User, Book, Wallet, LibraryItem, Favorite, Order)
│   │   ├── schemas.py       (camel-case Pydantic contracts)
│   │   ├── api\{deps.py, routes\{auth,books,me}.py}
│   │   ├── core\{config,database,security}.py
│   │   ├── db\seed.py       (demo catalog + demo account)
│   │   └── services\search.py (Persian normalization)
│   └── tests\
│       ├── __init__.py
│       ├── conftest.py      (throwaway SQLite + seeded fixtures)
│       ├── test_health.py
│       ├── test_auth.py
│       ├── test_books.py
│       ├── test_library.py
│       ├── test_wallet_purchase.py
│       └── unit\test_search.py
└── frontend\
    ├── package.json
    ├── index.html
    ├── tsconfig.json
    ├── vite.config.ts
    ├── vitest.config.ts
    ├── src\
    │   ├── main.ts
    │   ├── App.vue
    │   ├── assets\{main,pages}.css + hero-library.jpg
    │   ├── components\
    │   │   ├── book\{BookCard,BookCover,BookDetailContent,BookSection}.vue
    │   │   ├── layout\{AppHeader,AppFooter,AuthShell}.vue
    │   │   ├── search\SearchBox.vue
    │   │   └── ui\{FormField,ThemeToggle}.vue
    │   ├── composables\useTheme.ts
    │   ├── api\{account,auth,catalog,client}.ts
│   ├── data\{books,reviews}.ts
    │   ├── router\index.ts
    │   ├── stores\auth.ts
    │   ├── utils\{format,search,validation}.ts
    │   └── views\
    │       ├── HomeView.vue
    │       ├── SearchView.vue
    │       ├── BookDetailView.vue
    │       ├── DashboardView.vue
    │       ├── AboutView.vue
    │       ├── ContactView.vue
    │       ├── LoginView.vue
    │       ├── RegisterView.vue
    │       └── ReaderView.vue
    └── tests\unit\
        ├── setup.ts
        ├── AboutView.spec.ts
        ├── AppHeader.spec.ts
        ├── BookCard.spec.ts
        ├── BookCover.spec.ts
        ├── BookDetailView.spec.ts
        ├── ContactView.spec.ts
        ├── DashboardView.spec.ts
        ├── FormField.spec.ts
        ├── HomeView.spec.ts
        ├── LoginView.spec.ts
    ├── ReaderView.spec.ts
    ├── RegisterView.spec.ts
        ├── SearchBox.spec.ts
        ├── SearchView.spec.ts
        ├── ThemeToggle.spec.ts
        ├── format.spec.ts
        ├── search.spec.ts
        └── useTheme.spec.ts

---

## 3. Mandatory Workflow for Every New Feature

No feature code may be written before the following gates pass, in order:

### Gate 1 — Task-List.md entry
Add a row to Task-List.md with: Feature ID, name, linked SPEC.md and PLAN.md
paths, Status Planning.

### Gate 2 — SPEC.md
Create specs/{feature-id}-{feature-slug}/SPEC.md. Answers WHAT and WHY,
never HOW. Required sections: User Story, Acceptance Criteria, Out of Scope,
Non-Functional Requirements, Open Questions.

### Gate 3 — PLAN.md
Create specs/{feature-id}-{feature-slug}/PLAN.md. Answers HOW.
Required sections: Backend Design, Frontend Design, Test Plan (TDD),
Migration Notes, Risks & Mitigations.

### Gate 4 — ADR (if architectural decision made)
New pattern, technology, or cross-cutting concern → ADR in docs/adr/.

### Gate 5 — Implementation (TDD)
1. Write failing tests (Red).
2. Minimal implementation to pass (Green).
3. Refactor.
4. Update Task-List.md status to Done.

---

## 4. Agent Behavioral Rules

### 4.1 Test-First Enforcement
- Every new API endpoint must have a test before implementation.
- Every new component or composable must have a Vitest test before implementation.
- Never write implementation code without a failing test.

### 4.2 ADR Discipline
Write an ADR when: choosing between viable approaches; introducing a
dependency; changing a documented decision; establishing a convention.
Do not write an ADR for: bug fixes; style; trivial decisions.
When superseding: mark old as Superseded by ADR-XXXX, never rewrite.

### 4.3 Frontend Testing Rules
- Use @testing-library/vue with render, not shallowMount.
- Prefer semantic queries (getByRole, getByText) over CSS selectors.
- Fresh createPinia() in beforeEach for store tests.
- Mock API calls at network or service boundary.

### 4.4 Backend Testing Rules
- Use pytest with TestClient or httpx.AsyncClient.
- tests/unit/ for pure logic; tests/integration/ for endpoints.
- Use fixtures in conftest.py.
- Test success and error paths.

### 4.5 Commit Messages
Conventional Commits: feat(...), test(...), docs(...), fix(...), chore(...).

### 4.6 Parallel Agent Work (OpenCode, DeepSeek, Buffy)

Several AI tools work on this repository. To stop their changes colliding:

1. **One agent, one branch.** Start on a `feature/FEAT-XXX-*` branch and check
   `git branch --show-current` plus `git status` before editing. Never start on
   a dirty tree.
2. **One feature, one file set.** An agent may only create or edit the files
   that belong to its own Task-List row: its `specs/FEAT-XXX-*/` folder, its
   backend modules/tests, its frontend views/components/tests. Never reformat,
   rename or delete another feature's files.
3. **Pull before starting:** `git fetch && git rebase origin/main` (or the
   shared integration branch). Resolve conflicts in your own hunk only.
4. **Commit only your own paths** (`git add <paths>`) with
   `feat(FEAT-XXX): ...` / `test(...)` / `docs(...)` messages. Do not amend or
   rebase commits written by another tool.
5. **Forbidden while others may have work in the tree:** `git push --force`,
   `git reset --hard`, `git checkout -- .`, committing directly to `main`.
6. **Shared files** (`AGENTS.md`, `Task-List.md`, `frontend/src/router/index.ts`,
   `frontend/src/main.ts`): the later feature rebases and re-applies its own
   hunk; it never overwrites the other feature's lines.
7. **The design reference `D:\auction-shop-dev` is read-only.** Never edit it
   and never copy its React/Tailwind code into `frontend/`; port behaviour only.
8. Before handing work over, report the branch, the files touched and the
   checks actually run so the next agent can rebase safely.

### 4.7 File Naming
- Python: snake_case modules, PascalCase classes.
- Vue: PascalCase.vue.
- Composables: useCamelCase.ts.
- Tests: *.test.ts (frontend), test_*.py (backend).

---

## 5. What Agents Must NEVER Do
- Never implement without Task-List entry, SPEC.md, PLAN.md.
- Never modify an accepted ADR (supersede it).
- Never write implementation before a failing test.
- Never add a production dependency without an ADR.
- Never commit directly to main.
- Never hardcode secrets.

---

## 6. ADR Template

# ADR-XXXX: Short Present-Tense Verb Phrase

## Status
Proposed | Accepted | Superseded by ADR-XXXX | Deprecated

## Context
What situation or problem prompted this decision?

## Options Considered
1. Option A — pros, cons.
2. Option B — pros, cons.

## Decision
We chose Option X because {reason}.

## Consequences
- Positive: ...
- Negative: ...
- Neutral: ...

## References
- Links.

---

## 7. Commands

| Task | Command |
|------|---------|
| Backend tests | cd D:\ES-project\backend && py -m pytest -v |
| Run backend | cd D:\ES-project\backend && py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 |
| API docs | http://127.0.0.1:8000/docs (readiness: /health/ready) |
| Demo account | sara@example.com / password123 (seeded with wallet and library) |
| Demo admin | admin@example.com / admin12345 — admin console at http://127.0.0.1:5174/admin |
| Run frontend | cd D:\ES-project\frontend && npm run dev   (http://127.0.0.1:5174) |
| Frontend tests | cd D:\ES-project\frontend && npm test |
| Frontend typecheck | cd D:\ES-project\frontend && npm run typecheck |
| Frontend build | cd D:\ES-project\frontend && npm run build |
| Lint backend | cd D:\ES-project\backend && ruff check . |

> Python on this host is only on the `py` launcher (`python` is the Microsoft Store
> alias). Dependencies: `py -m pip install -e ".[dev]"`.
> The frontend calls the API at `VITE_API_URL` (default `http://127.0.0.1:8000`);
> the public catalog falls back to bundled data when the API is offline (ADR-0013).

---

Last updated: 2026-11-28


---

# ضمیمه: تصمیم‌های معماری (ADR)


---

## docs/adr/0001-use-vue-fastapi-tdd.md

# ADR-0001: Use Vue.js 3 + FastAPI with Mandatory TDD

## Status
Accepted

## Context
Small team; need a frontend/backend stack with strong typed and tested
ecosystems, async-native on the backend, and strict regression protection
for a money- and permission-sensitive domain.

## Options Considered

1. Vue.js 3 + FastAPI - typed, testable, async-first.
2. React + Django - heavier, less async-native.
3. Svelte + Express - weaker typed backend story.

## Decision
Vue.js 3 + FastAPI with mandatory TDD, enforced via AGENTS.md sections 3
and 4.

## Consequences

- Positive: fast feedback, regression safety, clean layers, OpenAPI contract.
- Negative: slower initial velocity vs untested prototype.
- Neutral: requires discipline.

## References

- AGENTS.md sections 3, 4
- SAD.md section 2
- REQUIREMENTS-TRACE.md section 1

Last updated: 2026-11-22

---

## docs/adr/0002-database-portability.md

# ADR-0002: SQLite for Dev/Test, PostgreSQL for Production

## Status
Accepted

## Context
Developers should not need PostgreSQL locally; CI must be fast; production
needs PostgreSQL reliability and concurrency.

## Options Considered

1. PostgreSQL everywhere - heavy local setup, slower CI.
2. SQLite everywhere - not production-grade for concurrency.
3. SQLite dev/test + PostgreSQL prod behind a portable abstraction.

## Decision
Option 3. Application code must not depend on engine-specific features.
All differences live in the Repository layer and dialect-guarded migrations.
Compatibility rules are codified in SAD section 4.3.

## Consequences

- Positive: fast local dev, fast CI, production-grade database.
- Negative: requires discipline to avoid PG-only features in shared code.
- Neutral: PG-only integration tests run separately in CI.

## References

- SAD.md section 4
- AGENTS.md section 4.4
- REQUIREMENTS-TRACE.md section 1

Last updated: 2026-11-22

---

## docs/adr/0003-no-container-deployment.md

# ADR-0003: Bare-Metal Deployment, No Containers

## Status
Accepted

## Context
The project owner explicitly does not want Docker or container orchestration.
The initial deployment target is a single Linux host.

## Options Considered

1. Docker + docker-compose - standard but rejected by the owner.
2. Kubernetes - overkill and rejected.
3. Bare-metal with systemd + Nginx - chosen.

## Decision
Deploy as native processes:
- FastAPI served by uvicorn behind Nginx, managed by systemd.
- Frontend static build served by Nginx.
- PostgreSQL installed natively on the host.
- CI uses native runner setup (actions/setup-python, actions/setup-node).

## Consequences

- Positive: simple mental model, no container overhead, direct host access.
- Negative: less reproducible across machines; environment drift risk.
  Mitigation: pin Python/Node versions and document host setup in SAD
  section 10.
- Neutral: horizontal scaling requires a future ADR.

## References

- SAD.md section 10
- AGENTS.md section 4.2

Last updated: 2026-11-22

---

## docs/adr/0004-no-redis-in-v1.md

# ADR-0004: No Redis in v1 - In-Process Cache

## Status
Accepted

## Context
The project owner does not want Redis in v1. Some read-heavy data
(category tree, book cover metadata) benefits from caching.

## Options Considered

1. Redis - rejected for v1 by owner.
2. No caching at all - leaves easy performance wins on the table.
3. In-process TTL cache via cachetools - chosen.

## Decision
Use cachetools.TTLCache per worker. Cache is hidden behind an interface
(InProcessCache) so a distributed cache can replace it later without
touching call sites. Invalidation is explicit on write operations in the
Service layer. Keep worker count small in v1.

## Consequences

- Positive: no extra service to operate; minimal ops overhead.
- Negative: per-worker inconsistency on multi-worker deployments.
  Mitigation: keep workers few in v1; explicit invalidation.
- Neutral: introducing Redis later requires a superseding ADR.

## References

- SAD.md section 8.2
- REQUIREMENTS-TRACE.md section 1

Last updated: 2026-11-22

---

## docs/adr/0010-book-types-and-wallet.md

# ADR-0010: Book Types, Sample Files, and Simulated Wallet

## Status
Accepted

## Context
The requirements document introduces:
- Text and audio books (REQ-GEN-04).
- Free preview samples (REQ-GEN-05, REQ-ADM-10).
- Purchase via wallet or payment gateway (REQ-USR-01).

## Options Considered

1. Two separate entities TextBook and AudioBook - cleaner typing but
   doubles CRUD surface and splits the catalog.
2. Single Book entity with type enum and nullable audio/sample URLs -
   simpler and matches the shared catalog/search needs.
3. Real payment gateway in v1 - rejected as out of scope.

## Decision
- Book stays a single entity with:
  - type: "text" or "audio"
  - file_url: required
  - sample_url: optional
  - audio_url: optional (only for audio type)
  - translator, toc: optional text fields
  - status: draft | pending_review | approved | rejected
- Wallet is introduced as first-class entities:
  - Wallet(user_id, balance)
  - WalletTransaction(wallet_id, amount, type, reference, created_at)
- Payment gateway is out of scope for v1. Real gateway integration requires
  a future ADR.

## Consequences

- Positive: one search/catalog pipeline for both media types; auditable
  wallet transactions; no external payment dependency in v1.
- Negative: Book gains nullable fields; Service must enforce per-type rules.
- Neutral: gateway integration requires a future ADR and a new feature.

## References

- REQUIREMENTS-TRACE.md sections 6, 7
- SAD.md section 6

Last updated: 2026-11-22

---

## docs/adr/0011-vue-frontend-toolchain.md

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

---

## docs/adr/0012-text-only-catalog.md

# ADR-0012: Ship a Text-Only Catalog

## Status
Accepted

## Context
`srs.md` and ADR-0010 modelled two book kinds, `text` and `audio`, and the
frontend surfaced a kind badge plus a kind filter. The product owner has now
asked for a site in the spirit of Ketabrah.com **without audiobooks**: the
launch catalog, the search filters and every card should describe text books
only. Keeping a second, empty kind would leave dead UI and a filter that always
returns nothing.

## Options Considered
1. Keep `BookKind` and only hide the audio filter — least code churn, but the
   data model and the cards still advertise a product line we do not sell, and
   `searchBooks({kind:'audio'})` would stay as untested-in-practice surface.
2. Keep `kind` with a single value `'text'` — type churn without benefit; every
   new book still has to restate a constant.
3. Remove `BookKind` and the `kind` field entirely, and drop the kind filter —
   the model matches the product, at the cost of touching the fixtures and three
   tests.

## Decision
We chose Option 3. `Book` loses `kind`, `BookKind` and `KindFilter` are deleted,
the card/detail badges show only the discount badge, and the search page filters
by price and subject. `b5` («اثر مرکب») and its review stay in the catalog as a
text title with a reworded description.

## Consequences
- Positive: one catalog shape, no empty filter, simpler search contract; the
  `Book` type stays the API boundary for FEAT-006.
- Negative: reintroducing audio later means a new ADR, a migration and a
  filter — intentionally explicit.
- Neutral: SRS requirement IDs that mention audio books are marked as descoped
  for this milestone in `Task-List.md`.

## References
- `srs.md` (book kinds), `docs/adr/0010-book-types-and-wallet.md`
- `specs/FEAT-005-book-detail/SPEC.md`, `specs/FEAT-004-search/SPEC.md`

---

## docs/adr/0013-runtime-api-and-token-auth.md

# ADR-0013: Serve the catalog from a runtime API with bearer tokens

## Status
Accepted

## Context
Every frontend screen was built on bundled mock modules (`data/books.ts`, `data/account.ts`)
while the backend exposed only `/health/live`. Before the milestone hand-over the account,
catalog, wallet and reading flows had to become real, without a week of infrastructure work
or a rewrite of the existing views. Three choices had to be made together: how the client
authenticates, how passwords are hashed, and what the public pages show when the API is not
running.

## Options Considered
1. **Session cookies + server-rendered guard** — simplest revocation, but it needs CSRF
   handling, a same-site deployment story and a router rewrite; the Vite dev server and the
   API already run on different ports.
2. **Bearer JWT in `Authorization` + token in `localStorage`** — no CSRF surface, works
   across ports, trivial for the typed client to attach; revocation needs a token lifetime
   short enough to be acceptable, and XSS becomes the main risk.
3. **Keep mocks and document the gap** — zero risk today, but the delivered product cannot
   register, log in, buy or read.

Hashing: `passlib[argon2]` was already listed, but passlib is unmaintained and imports the
`crypt` module that Python 3.13 removed; the project runs Python 3.14. `argon2-cffi` is the
maintained library passlib wrapped.

Availability: the public catalog (home, search, detail) must never render empty during a
demo if the API process is not started.

## Decision
We chose **Option 2** with `argon2-cffi` and a **catalog-only offline fallback**:
- `POST /api/v1/auth/*` returns `{accessToken, tokenType, user}`; the client stores the token
  in `localStorage` and sends `Authorization: Bearer …` through one `apiRequest` helper.
- Every `/api/v1/me/*` route derives the user from the token and scopes rows by `user.id`.
- `src/api/catalog.ts` catches transport failures and answers from the bundled catalog;
  authenticated flows (`/dashboard`, `/read/:id`, purchase, favorites) never fall back and
  surface the API error instead.
- `passlib` is replaced by `argon2-cffi` in `pyproject.toml`.

## Consequences
- Positive: the runtime is real (SQLite + SQLAlchemy 2.0 async) with 46 backend tests, and
  the public pages stay demo-able without a backend.
- Positive: one HTTP boundary (`src/api/client.ts`) keeps auth headers, Persian error
  messages and the base URL in a single place.
- Negative: `localStorage` tokens are readable by any script on the page; a production
  revision should use an HttpOnly refresh cookie and a short access token.
- Negative: the catalog fallback can hide a broken API during demos; the API status is
  therefore documented in the README and `/health/ready`.
- Neutral: no refresh-token rotation yet; the access token lives 120 minutes.

## References
- ADR-0011 (Vue toolchain), ADR-0012 (text-only catalog)
- `specs/FEAT-001-auth/PLAN.md`, `specs/FEAT-025-api-client/PLAN.md`
- `backend/app/core/security.py`, `frontend/src/api/client.ts`

---

## docs/adr/0014-admin-role-authorization.md

# ADR-0014: Authorize the admin console by server-verified user role

## Status
Accepted

## Context
FEAT-001 already stores a `role` on every user (`user` by default) and issues a
bearer access token that only carries the user id. FEAT-006 (book CRUD) and
FEAT-012 (user management) now need an admin-only area. The project has no
permission table, no admin session store and no policy engine, and adding one
would be a large detour for a single milestone with three roles.

Options considered:
1. **Role claim inside the JWT** — cheap, but a role change or a block only takes
   effect after the token expires (120 minutes), and a demoted admin keeps
   writing until then.
2. **Load the user from the token, then compare `user.role` in a FastAPI
   dependency** — one indexed primary-key read per request, changes apply on the
   next request, no new dependency.
3. **Permission tables / policy engine (Casbin, Oso)** — flexible, but another
   dependency, a migration and an ADR-heavy abstraction for three roles.

## Decision
We chose **Option 2**. `get_current_user` resolves the user from the token's
subject on every request, and `get_current_admin` returns 403 unless that freshly
loaded row has `role == "admin"` and the account is active. The Vue router guard
(`meta.requiresAdmin`) only improves the user experience; it is never the
security boundary. Self-demotion and self-block are refused so the console cannot
lock itself out.

## Consequences
- Positive: role and block changes take effect immediately; no new dependency;
  the same dependency protects future publisher routes (FEAT-007).
- Negative: one extra `SELECT` per authenticated request (already required for
  scoped `/me/*` routes, so no extra cost in practice).
- Neutral: the token format stays id-only, so logout/refresh work planned for
  FEAT-001 v2 does not need to revisit authorization.

## References
- `backend/app/api/deps.py`, `backend/app/api/routes/admin.py`
- `docs/adr/0013-runtime-api-and-token-auth.md`
- `docs/REQUIREMENTS-TRACE.md` §4 (REQ-ADM-01…07)

---

## docs/adr/0015-rbac-roles-and-permissions.md

# ADR-0015: Separate Roles from Users with Database-Backed Permissions

## Status

Accepted — 2026-11-30

## Context

ADR-0014 guarded the admin console with a single boolean-ish column,
`users.role in {user, admin, publisher}`. That cannot express the product's real
responsibilities: catalog editors must not touch accounts, support staff need
read access to users and orders, and a new colleague may take over part of an
existing administrator's duties. The homework also requires a role/permission
matrix, a documented database design and server-side enforcement.

## Options Considered

1. **Keep the single `users.role` column and add more enum values.** Simple, but
   every new combination needs a code change, one person cannot hold two roles,
   and the matrix would have to be hardcoded in both backend and frontend.
2. **Store permissions directly on the user.** Flexible but unmanageable: no
   reusable bundles, no way to revoke a responsibility consistently.
3. **Roles + permissions with join tables (RBAC).** `roles`,
   `permissions`, `role_permissions`, `user_roles`, with the permission catalog
   defined in code and mirrored into the database. More tables, but the matrix
   is data, assignments are transferable, and authorization is one indexed join.

## Decision

We chose Option 3. Authorization is resolved per request from `user_roles →
role_permissions → permissions`; each admin route declares
`require_permission("…")`. `users.role` is kept only as a mirrored display
column for backwards compatibility and is rewritten whenever the role set
changes. `super_admin` keeps an immutable permission set, and the system refuses
to remove the last active super administrator. Every sensitive change appends to
`audit_logs`.

## Consequences

- Positive: new responsibilities are a data change, not a deployment; one user
  can hold several roles; server-side enforcement is testable per permission.
- Positive: the audit trail makes role changes reviewable.
- Negative: two more join tables and a permission catalog to keep coherent; the
  legacy column must stay in sync.
- Neutral: permission checks are read-only joins, so caching can be added later
  without changing call sites.

## References

- `docs/role-permission-matrix.md`, `DATABASE-DESIGN.md`,
  `docs/dashboard-specification.md`
- `specs/FEAT-027-rbac-dashboards/{SPEC,PLAN}.md`
- ADR-0014 (admin role authorization), superseded in scope by this ADR for the
  admin console guard.

---

## docs/adr/0016-playwright-e2e-testing.md

# ADR-0016: Use Playwright for Browser End-to-End Tests

## Status

Accepted — 2026-12-20

## Context

The homework requires real browser tests of the main flows (login, RBAC
menus, role assignment, CRUD) and the test plan (`docs/test-plan.md` §۳.۸)
already lists the scenarios, but Vitest runs in jsdom and cannot exercise the
Vue app against the real FastAPI + SQLite stack. Adding a browser test tool is
a new development dependency and a cross-cutting convention, so it needs an
ADR under AGENTS.md §4.2.

Constraints: the project has no containers (ADR-0003), the host is Windows with
`py` as the only Python launcher, and the public Playwright browser CDN is not
reachable from some networks (it answered `403 Access denied` during the first
install attempt).

## Options Considered

1. **Cypress** — good DX, but its default binary download has the same
   regional access problem and it runs inside an iframe model that is a poor
   fit for verifying direct API `403`s.
2. **Playwright Test (`@playwright/test`)** — first-class multi-context,
   built-in `request` fixture for API-level RBAC checks, and can launch the
   locally installed Chrome/Edge through `channel` instead of downloading a
   browser. One dev dependency, no runtime dependency.
3. **Manual browser checklist only** — no repeatability, no evidence in CI.

## Decision

We chose Option 2. Playwright Test is a **devDependency of `frontend`** and
lives in `frontend/e2e/`. `playwright.config.ts` starts two throwaway servers
itself:

- the FastAPI backend on port **8001** with a separate SQLite file
  (`backend/e2e.db`, deleted before every run) and CORS for port 5175;
- the Vite dev server on port **5175** with `VITE_API_URL` pointing at 8001.

So `dev.db` and the normal dev servers (8000 / 5174) are never touched. The
browser is the system-installed Chrome by default (`channel: 'chrome'`);
`E2E_CHANNEL=msedge` or `E2E_BROWSER=chromium` switches it when a downloaded
Chromium is available. Tests run with **one worker** because they share the
seeded database in a fixed order and clean up the state they change.

## Consequences

- Positive: real browser + real API + real SQLite; direct `403` checks on the
  API use the `request` fixture; no extra service to run for developers.
- Positive: no production dependency, no container, no change to the schema.
- Negative: one more devDependency and test folder; the system browser must be
  installed (Edge ships with Windows, Chrome is common).
- Negative: tests are not parallel by design, so the suite takes longer than
  unit tests.
- Neutral: `frontend/e2e-report/` and `frontend/test-results/` are ignored by
  git.

## References

- `docs/test-plan.md` §۳.۸, §۴
- `frontend/playwright.config.ts`, `frontend/e2e/`
- AGENTS.md §4.2 (ADR discipline), §5 (dependencies need an ADR)
