from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class ApiModel(BaseModel):
    """Camel-case JSON so the Vue client can consume responses unchanged."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


class UserOut(ApiModel):
    id: int
    email: str
    full_name: str
    role: str
    created_at: datetime
    roles: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)


class RegisterRequest(ApiModel):
    email: str = Field(pattern=EMAIL_PATTERN, max_length=255)
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(ApiModel):
    email: str = Field(pattern=EMAIL_PATTERN, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class AuthResponse(ApiModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class BookOut(ApiModel):
    id: str
    title: str
    author: str
    translator: str | None = None
    publisher: str
    category: str
    price: int
    discount_percent: int | None = None
    is_new: bool = False
    is_bestseller: bool = False
    is_special_offer: bool = False
    description: str
    toc: list[str]
    sample: str
    rating: float
    rating_count: int


class BookDetailOut(BookOut):
    content: str | None = None
    is_owned: bool = False
    is_favorite: bool = False


class BookPage(ApiModel):
    items: list[BookOut]
    total: int
    page: int
    page_size: int


class HomeSectionOut(ApiModel):
    id: str
    title: str
    books: list[BookOut]


class HomeOut(ApiModel):
    sections: list[HomeSectionOut]


class LibraryItemOut(ApiModel):
    book_id: str
    progress: int
    purchased_at: datetime
    last_read_at: datetime
    book: BookOut


class FavoriteRequest(ApiModel):
    book_id: str = Field(min_length=1, max_length=40)


class WalletTransactionOut(ApiModel):
    id: int
    title: str
    amount: int
    created_at: datetime


class WalletOut(ApiModel):
    balance: int
    transactions: list[WalletTransactionOut]


class TopUpRequest(ApiModel):
    amount: int = Field(gt=0, le=10_000_000)


class PurchaseRequest(ApiModel):
    book_ids: list[str] = Field(min_length=1, max_length=20)


class OrderOut(ApiModel):
    id: int
    code: str
    total: int
    status: str
    created_at: datetime
    book_ids: list[str]


class PurchaseResponse(ApiModel):
    order: OrderOut
    balance: int


class ProgressRequest(ApiModel):
    progress: int = Field(ge=0, le=100)


class BookContentOut(ApiModel):
    book_id: str
    title: str
    content: str
    progress: int


PriceFilter = Literal["all", "free", "paid"]
Role = Literal["user", "admin", "publisher"]


class AdminBookIn(ApiModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=160)
    translator: str | None = Field(default=None, max_length=160)
    publisher: str = Field(min_length=1, max_length=160)
    category: str = Field(min_length=1, max_length=40)
    price: int = Field(ge=0, le=100_000_000)
    discount_percent: int | None = Field(default=None, ge=0, le=90)
    is_new: bool = False
    is_bestseller: bool = False
    is_special_offer: bool = False
    description: str = ""
    toc: list[str] = Field(default_factory=list)
    sample: str = ""
    content: str | None = None


class AdminBookUpdate(ApiModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=160)
    translator: str | None = Field(default=None, max_length=160)
    publisher: str | None = Field(default=None, min_length=1, max_length=160)
    category: str | None = Field(default=None, min_length=1, max_length=40)
    price: int | None = Field(default=None, ge=0, le=100_000_000)
    discount_percent: int | None = Field(default=None, ge=0, le=90)
    is_new: bool | None = None
    is_bestseller: bool | None = None
    is_special_offer: bool | None = None
    description: str | None = None
    toc: list[str] | None = None
    sample: str | None = None
    content: str | None = None


class AdminUserOut(ApiModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    library_count: int = 0
    order_count: int = 0
    roles: list[str] = Field(default_factory=list)


class AdminUserUpdate(ApiModel):
    role: Role | None = None
    is_active: bool | None = None


class AdminOrderOut(ApiModel):
    code: str
    customer_email: str
    total: int
    status: str
    created_at: datetime
    book_count: int


class AdminStatsOut(ApiModel):
    total_books: int
    total_users: int
    total_orders: int
    revenue: int
    total_library_items: int
    recent_orders: list[AdminOrderOut]


# --- RBAC (FEAT-027 / ADR-0015) -------------------------------------------------


class PermissionOut(ApiModel):
    key: str
    label: str
    group: str
    description: str = ""


class RoleOut(ApiModel):
    id: int
    key: str
    name: str
    description: str = ""
    is_system: bool = False
    is_active: bool = True
    permissions: list[str] = Field(default_factory=list)
    user_count: int = 0


class RoleIn(ApiModel):
    key: str = Field(pattern=r"^[a-z][a-z0-9_]{2,30}$")
    name: str = Field(min_length=2, max_length=80)
    description: str = Field(default="", max_length=300)
    permissions: list[str] = Field(default_factory=list, max_length=60)


class RoleUpdate(ApiModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=300)
    is_active: bool | None = None


class RolePermissionsIn(ApiModel):
    permissions: list[str] = Field(default_factory=list, max_length=60)


class UserRolesIn(ApiModel):
    role_keys: list[str] = Field(min_length=1, max_length=10)


class AuditLogOut(ApiModel):
    id: int
    actor_email: str
    action: str
    entity_type: str
    entity_id: str
    detail: str
    created_at: datetime
