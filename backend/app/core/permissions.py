"""Role and permission catalog (FEAT-027, ADR-0015).

The catalog is code-defined so a deployment cannot silently lose a
permission; role *assignments* stay in the database and are editable at
runtime by roles.manage.
"""

from __future__ import annotations

ADMIN_PANEL_PERMISSION = "dashboard.view"

PERMISSION_CATALOG: list[dict[str, str]] = [
    {
        "key": "dashboard.view",
        "label": "ورود به کنسول مدیریت",
        "group": "داشبورد",
        "description": "دسترسی به مسیر /admin و منوی مدیریت.",
    },
    {
        "key": "stats.read",
        "label": "مشاهدهٔ شاخص‌های کلیدی",
        "group": "داشبورد",
        "description": "کارت‌های آماری و آخرین سفارش‌ها در نمای کلی.",
    },
    {
        "key": "books.read",
        "label": "مشاهدهٔ فهرست کتاب‌ها",
        "group": "کتاب‌ها",
        "description": "جدول کتاب‌ها و جست‌وجوی مدیریتی.",
    },
    {
        "key": "books.create",
        "label": "افزودن کتاب",
        "group": "کتاب‌ها",
        "description": "ثبت کتاب جدید در کاتالوگ.",
    },
    {
        "key": "books.update",
        "label": "ویرایش کتاب",
        "group": "کتاب‌ها",
        "description": "تغییر مشخصات، قیمت و تخفیف کتاب.",
    },
    {
        "key": "books.delete",
        "label": "حذف کتاب",
        "group": "کتاب‌ها",
        "description": "حذف کتاب از کاتالوگ (به‌جز کتاب‌های سفارش‌شده).",
    },
    {
        "key": "users.read",
        "label": "مشاهدهٔ کاربران",
        "group": "کاربران",
        "description": "فهرست حساب‌ها همراه با فعالیت و نقش‌ها.",
    },
    {
        "key": "users.update",
        "label": "فعال/غیرفعال کردن کاربران",
        "group": "کاربران",
        "description": "قفل کردن دسترسی یک حساب بدون حذف داده‌های آن.",
    },
    {
        "key": "users.roles.manage",
        "label": "تخصیص نقش به کاربران",
        "group": "کاربران",
        "description": "جایگزینی مجموعهٔ نقش‌های یک کاربر.",
    },
    {
        "key": "roles.read",
        "label": "مشاهدهٔ نقش‌ها و مجوزها",
        "group": "نقش‌ها",
        "description": "ماتریس نقش/مجوز و تعداد کاربران هر نقش.",
    },
    {
        "key": "roles.manage",
        "label": "ایجاد و ویرایش نقش‌ها",
        "group": "نقش‌ها",
        "description": "ساخت نقش جدید و تغییر مجوزهای نقش.",
    },
    {
        "key": "audit.read",
        "label": "مشاهدهٔ تاریخچهٔ فعالیت",
        "group": "نظارت",
        "description": "گزارش تغییرات حساس مانند نقش‌ها و کاربران.",
    },
    {
        "key": "orders.read",
        "label": "مشاهدهٔ سفارش‌ها",
        "group": "فروش",
        "description": "سفارش‌های ثبت‌شده و مبالغ آن‌ها.",
    },
    {
        "key": "library.read",
        "label": "کتابخانهٔ شخصی",
        "group": "پنل کاربری",
        "description": "مشاهده و ادامهٔ مطالعهٔ کتاب‌های خریداری‌شده.",
    },
    {
        "key": "wallet.read",
        "label": "مشاهدهٔ کیف پول",
        "group": "پنل کاربری",
        "description": "موجودی و گردش حساب کیف پول.",
    },
    {
        "key": "wallet.topup",
        "label": "شارژ کیف پول",
        "group": "پنل کاربری",
        "description": "افزایش موجودی کیف پول.",
    },
    {
        "key": "orders.create",
        "label": "خرید کتاب",
        "group": "پنل کاربری",
        "description": "ثبت سفارش با موجودی کیف پول.",
    },
    {
        "key": "favorites.manage",
        "label": "مدیریت علاقه‌مندی‌ها",
        "group": "پنل کاربری",
        "description": "افزودن و حذف کتاب از فهرست علاقه‌مندی‌ها.",
    },
    {
        "key": "profile.edit",
        "label": "ویرایش پروفایل",
        "group": "پنل کاربری",
        "description": "تغییر نام نمایشی و اطلاعات حساب.",
    },
]

MEMBER_PERMISSIONS: tuple[str, ...] = (
    "library.read",
    "wallet.read",
    "wallet.topup",
    "orders.create",
    "favorites.manage",
    "profile.edit",
)

# key, name, description, default permissions (None = every catalog entry).
ROLE_CATALOG: list[dict] = [
    {
        "key": "super_admin",
        "name": "مدیر سیستم",
        "description": "دسترسی کامل به کنسول مدیریت، کاربران، نقش‌ها و تاریخچهٔ فعالیت.",
        "permissions": None,
    },
    {
        "key": "content_manager",
        "name": "مدیر محتوا",
        "description": "مدیریت کاتالوگ و شاخص‌ها؛ بدون دسترسی به حساب‌ها و نقش‌ها.",
        "permissions": [
            "dashboard.view",
            "stats.read",
            "books.read",
            "books.create",
            "books.update",
            "books.delete",
            "audit.read",
        ],
    },
    {
        "key": "support_agent",
        "name": "پشتیبان فروش",
        "description": "پیگیری کاربران، سفارش‌ها و تاریخچهٔ فعالیت؛ بدون تغییر کاتالوگ.",
        "permissions": [
            "dashboard.view",
            "stats.read",
            "users.read",
            "orders.read",
            "audit.read",
        ],
    },
    {
        "key": "member",
        "name": "کاربر عادی",
        "description": "خرید، مطالعه و مدیریت کتابخانهٔ شخصی.",
        "permissions": list(MEMBER_PERMISSIONS),
    },
]

# Roles that keep a user inside the admin console (legacy ``users.role`` mirror).
CONSOLE_ROLE_KEYS = frozenset({"super_admin", "content_manager", "support_agent"})

LEGACY_ROLE_ROLES: dict[str, list[str]] = {
    "admin": ["super_admin"],
    "user": ["member"],
    "publisher": ["member"],
}


def all_permission_keys() -> list[str]:
    return [item["key"] for item in PERMISSION_CATALOG]


def default_permissions_for(role_key: str) -> list[str]:
    for definition in ROLE_CATALOG:
        if definition["key"] == role_key:
            configured = definition["permissions"]
            return list(configured) if configured is not None else all_permission_keys()
    return []
