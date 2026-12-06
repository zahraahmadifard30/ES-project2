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
