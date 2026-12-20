"""Admin console endpoints: catalog (FEAT-006), users (FEAT-012),
roles/permissions and audit trail (FEAT-027).

Every route declares the permission it needs, so authorization is enforced on
the server even when the Vue menu hides nothing (ADR-0015).
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_session
from app.core.permissions import CONSOLE_ROLE_KEYS, LEGACY_ROLE_ROLES
from app.models import (
    AuditLog,
    Book,
    Favorite,
    LibraryItem,
    Order,
    OrderItem,
    Permission,
    Role,
    User,
    user_roles,
)
from app.schemas import (
    AdminBookIn,
    AdminBookUpdate,
    AdminOrderOut,
    AdminStatsOut,
    AdminUserOut,
    AdminUserUpdate,
    AuditLogOut,
    BookOut,
    BookPage,
    PermissionOut,
    RoleIn,
    RoleOut,
    RolePermissionsIn,
    RoleUpdate,
    UserRolesIn,
)
from app.services.rbac import record_audit, require_permission, role_keys_for
from app.services.search import normalize_text, search_tokens

router = APIRouter(prefix="/admin", tags=["admin"])

RECENT_ORDER_LIMIT = 5
AUDIT_LIMIT = 100

# Permission dependencies resolved once at import (keeps FastAPI defaults simple).
CAN_READ_STATS = require_permission("stats.read")
CAN_READ_BOOKS = require_permission("books.read")
CAN_CREATE_BOOK = require_permission("books.create")
CAN_UPDATE_BOOK = require_permission("books.update")
CAN_DELETE_BOOK = require_permission("books.delete")
CAN_READ_USERS = require_permission("users.read")
CAN_UPDATE_USER = require_permission("users.update")
CAN_ASSIGN_ROLES = require_permission("users.roles.manage")
CAN_READ_ROLES = require_permission("roles.read")
CAN_MANAGE_ROLES = require_permission("roles.manage")
CAN_READ_AUDIT = require_permission("audit.read")


def _build_content(description: str, sample: str, toc: list[str]) -> str:
    paragraphs = [part for part in (sample, description) if part]
    for chapter in toc:
        paragraphs.append(f"{chapter}\n\n{description}" if description else chapter)
    return "\n\n".join(paragraphs)


def _search_text(book: Book) -> str:
    return normalize_text(f"{book.title} {book.author} {book.publisher}")


async def _next_book_id(session: AsyncSession) -> str:
    ids = (await session.scalars(select(Book.id))).all()
    taken = set(ids)
    used = [
        int(book_id[1:])
        for book_id in ids
        if book_id.startswith("b") and book_id[1:].isdigit()
    ]
    candidate = max(used, default=0) + 1
    while f"b{candidate}" in taken:
        candidate += 1
    return f"b{candidate}"


async def _book_or_404(session: AsyncSession, book_id: str) -> Book:
    book = await session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کتاب پیدا نشد.")
    return book


async def _activity_counts(session: AsyncSession) -> tuple[dict[int, int], dict[int, int]]:
    library = dict(
        (
            await session.execute(
                select(LibraryItem.user_id, func.count()).group_by(LibraryItem.user_id)
            )
        ).all()
    )
    orders = dict(
        (
            await session.execute(select(Order.user_id, func.count()).group_by(Order.user_id))
        ).all()
    )
    return {int(k): int(v) for k, v in library.items()}, {
        int(k): int(v) for k, v in orders.items()
    }


async def _roles_by_user(session: AsyncSession) -> dict[int, list[str]]:
    rows = (
        await session.execute(
            select(user_roles.c.user_id, Role.key)
            .join(Role, Role.id == user_roles.c.role_id)
            .order_by(Role.id)
        )
    ).all()
    mapping: dict[int, list[str]] = {}
    for user_id, key in rows:
        mapping.setdefault(int(user_id), []).append(key)
    return mapping


def _user_out(
    user: User, library_count: int, order_count: int, roles: list[str]
) -> AdminUserOut:
    return AdminUserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        library_count=library_count,
        order_count=order_count,
        roles=roles,
    )


async def _role_or_404(session: AsyncSession, role_id: int) -> Role:
    role = await session.scalar(
        select(Role).options(selectinload(Role.permission_rows)).where(Role.id == role_id)
    )
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="نقش پیدا نشد.")
    return role


def _role_out(role: Role, user_count: int) -> RoleOut:
    return RoleOut(
        id=role.id,
        key=role.key,
        name=role.name,
        description=role.description,
        is_system=role.is_system,
        is_active=role.is_active,
        permissions=sorted(item.key for item in role.permission_rows),
        user_count=user_count,
    )


async def _permission_rows(session: AsyncSession, keys: list[str]) -> list[Permission]:
    wanted = list(dict.fromkeys(keys))
    if not wanted:
        return []
    rows = (
        await session.scalars(select(Permission).where(Permission.key.in_(wanted)))
    ).all()
    found = {row.key for row in rows}
    missing = sorted(set(wanted) - found)
    if missing:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"مجوز ناشناخته: {', '.join(missing)}",
        )
    return list(rows)


async def _replace_roles(
    session: AsyncSession, user: User, role_keys: list[str], actor: User
) -> list[str]:
    wanted = list(dict.fromkeys(role_keys))
    roles = (await session.scalars(select(Role).where(Role.key.in_(wanted)))).all()
    found = {role.key for role in roles}
    missing = sorted(set(wanted) - found)
    if missing:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"نقش ناشناخته: {', '.join(missing)}",
        )
    inactive = sorted(role.key for role in roles if not role.is_active)
    if inactive:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"نقش غیرفعال است: {', '.join(inactive)}",
        )

    await session.execute(delete(user_roles).where(user_roles.c.user_id == user.id))
    for role in roles:
        await session.execute(
            user_roles.insert().values(
                user_id=user.id, role_id=role.id, assigned_by_id=actor.id
            )
        )
    user.role = "admin" if any(role.key in CONSOLE_ROLE_KEYS for role in roles) else "user"
    return [role.key for role in sorted(roles, key=lambda item: item.id)]


@router.get("/stats", response_model=AdminStatsOut)
async def stats(
    _: User = Depends(CAN_READ_STATS),
    session: AsyncSession = Depends(get_session),
) -> AdminStatsOut:
    total_books = int(await session.scalar(select(func.count()).select_from(Book)) or 0)
    total_users = int(await session.scalar(select(func.count()).select_from(User)) or 0)
    total_orders = int(await session.scalar(select(func.count()).select_from(Order)) or 0)
    total_library_items = int(
        await session.scalar(select(func.count()).select_from(LibraryItem)) or 0
    )
    revenue = int(
        await session.scalar(
            select(func.coalesce(func.sum(Order.total), 0)).where(Order.status == "paid")
        )
        or 0
    )

    recent = (
        await session.scalars(
            select(Order)
            .options(selectinload(Order.user), selectinload(Order.items))
            .order_by(Order.id.desc())
            .limit(RECENT_ORDER_LIMIT)
        )
    ).all()

    return AdminStatsOut(
        total_books=total_books,
        total_users=total_users,
        total_orders=total_orders,
        revenue=revenue,
        total_library_items=total_library_items,
        recent_orders=[
            AdminOrderOut(
                code=f"ORD-{1000 + order.id}",
                customer_email=order.user.email if order.user else "—",
                total=order.total,
                status=order.status,
                created_at=order.created_at,
                book_count=len(order.items),
            )
            for order in recent
        ],
    )


@router.get("/books", response_model=BookPage)
async def list_books(
    q: str | None = Query(default=None, max_length=120),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100, alias="pageSize"),
    _: User = Depends(CAN_READ_BOOKS),
    session: AsyncSession = Depends(get_session),
) -> BookPage:
    statement = select(Book)
    for token in search_tokens(q):
        statement = statement.where(Book.search_text.contains(token))

    total = await session.scalar(select(func.count()).select_from(statement.subquery())) or 0
    rows = (
        await session.scalars(
            statement.order_by(Book.created_at, Book.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()

    return BookPage(
        items=[BookOut.model_validate(book) for book in rows],
        total=int(total),
        page=page,
        page_size=page_size,
    )


@router.post("/books", response_model=BookOut, status_code=status.HTTP_201_CREATED)
async def create_book(
    payload: AdminBookIn,
    actor: User = Depends(CAN_CREATE_BOOK),
    session: AsyncSession = Depends(get_session),
) -> BookOut:
    data = payload.model_dump()
    content = data.pop("content", None)
    book = Book(
        id=await _next_book_id(session),
        content=content or _build_content(data["description"], data["sample"], data["toc"]),
        **data,
    )
    book.search_text = _search_text(book)
    session.add(book)
    await record_audit(
        session,
        actor=actor,
        action="book.created",
        entity_type="book",
        entity_id=book.id,
        detail=f"کتاب «{book.title}» ثبت شد.",
    )
    await session.commit()
    await session.refresh(book)
    return BookOut.model_validate(book)


@router.put("/books/{book_id}", response_model=BookOut)
async def update_book(
    book_id: str,
    payload: AdminBookUpdate,
    actor: User = Depends(CAN_UPDATE_BOOK),
    session: AsyncSession = Depends(get_session),
) -> BookOut:
    book = await _book_or_404(session, book_id)
    updates = payload.model_dump(exclude_unset=True)
    content = updates.pop("content", None)

    for field, value in updates.items():
        setattr(book, field, value)

    book.search_text = _search_text(book)
    if content is not None:
        book.content = content
    elif {"description", "sample", "toc"} & updates.keys():
        book.content = _build_content(book.description, book.sample, book.toc)

    await record_audit(
        session,
        actor=actor,
        action="book.updated",
        entity_type="book",
        entity_id=book.id,
        detail=f"کتاب «{book.title}» ویرایش شد.",
    )
    await session.commit()
    await session.refresh(book)
    return BookOut.model_validate(book)


@router.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: str,
    actor: User = Depends(CAN_DELETE_BOOK),
    session: AsyncSession = Depends(get_session),
) -> None:
    book = await _book_or_404(session, book_id)
    ordered = await session.scalar(select(OrderItem.id).where(OrderItem.book_id == book_id))
    if ordered is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="این کتاب در سفارش‌ها ثبت شده است و قابل حذف نیست.",
        )

    title = book.title
    await session.execute(delete(Favorite).where(Favorite.book_id == book_id))
    await session.execute(delete(LibraryItem).where(LibraryItem.book_id == book_id))
    await session.delete(book)
    await record_audit(
        session,
        actor=actor,
        action="book.deleted",
        entity_type="book",
        entity_id=book_id,
        detail=f"کتاب «{title}» حذف شد.",
    )
    await session.commit()


@router.get("/users", response_model=list[AdminUserOut])
async def list_users(
    _: User = Depends(CAN_READ_USERS),
    session: AsyncSession = Depends(get_session),
) -> list[AdminUserOut]:
    library_counts, order_counts = await _activity_counts(session)
    roles = await _roles_by_user(session)
    users = (await session.scalars(select(User).order_by(User.id))).all()
    return [
        _user_out(
            user,
            library_counts.get(user.id, 0),
            order_counts.get(user.id, 0),
            roles.get(user.id, []),
        )
        for user in users
    ]


@router.patch("/users/{user_id}", response_model=AdminUserOut)
async def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    admin: User = Depends(CAN_UPDATE_USER),
    session: AsyncSession = Depends(get_session),
) -> AdminUserOut:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کاربر پیدا نشد.")

    if user.id == admin.id:
        if payload.role is not None and payload.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="نمی‌توانید نقش حساب خودتان را تغییر دهید.",
            )
        if payload.is_active is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="نمی‌توانید حساب خودتان را غیرفعال کنید.",
            )

    if payload.role is not None:
        user.role = payload.role
        await _replace_roles(
            session, user, LEGACY_ROLE_ROLES.get(payload.role, ["member"]), admin
        )
    if payload.is_active is not None:
        user.is_active = payload.is_active
    await record_audit(
        session,
        actor=admin,
        action="user.updated",
        entity_type="user",
        entity_id=user.id,
        detail=f"کاربر {user.email} به‌روزرسانی شد (فعال: {user.is_active}).",
    )
    await session.commit()
    await session.refresh(user)

    library_counts, order_counts = await _activity_counts(session)
    roles = await _roles_by_user(session)
    return _user_out(
        user,
        library_counts.get(user.id, 0),
        order_counts.get(user.id, 0),
        roles.get(user.id, []),
    )


@router.put("/users/{user_id}/roles", response_model=AdminUserOut)
async def assign_user_roles(
    user_id: int,
    payload: UserRolesIn,
    admin: User = Depends(CAN_ASSIGN_ROLES),
    session: AsyncSession = Depends(get_session),
) -> AdminUserOut:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کاربر پیدا نشد.")

    current = set(await role_keys_for(session, user))
    losing_super_admin = "super_admin" in current and "super_admin" not in payload.role_keys
    if losing_super_admin:
        if user.id == admin.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="نمی‌توانید نقش مدیر سیستم را از حساب خودتان بگیرید.",
            )
        remaining = int(
            await session.scalar(
                select(func.count(func.distinct(user_roles.c.user_id)))
                .join(Role, Role.id == user_roles.c.role_id)
                .join(User, User.id == user_roles.c.user_id)
                .where(
                    Role.key == "super_admin",
                    User.is_active.is_(True),
                    user_roles.c.user_id != user.id,
                )
            )
            or 0
        )
        if remaining == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="سیستم باید حداقل یک مدیر سیستم فعال داشته باشد.",
            )

    assigned = await _replace_roles(session, user, payload.role_keys, admin)
    await record_audit(
        session,
        actor=admin,
        action="user.roles.updated",
        entity_type="user",
        entity_id=user.id,
        detail=f"نقش‌های {user.email}: {', '.join(assigned)}",
    )
    await session.commit()
    await session.refresh(user)

    library_counts, order_counts = await _activity_counts(session)
    return _user_out(
        user,
        library_counts.get(user.id, 0),
        order_counts.get(user.id, 0),
        assigned,
    )


@router.get("/permissions", response_model=list[PermissionOut])
async def list_permissions(
    _: User = Depends(CAN_READ_ROLES),
    session: AsyncSession = Depends(get_session),
) -> list[PermissionOut]:
    rows = (await session.scalars(select(Permission).order_by(Permission.id))).all()
    return [
        PermissionOut(
            key=row.key, label=row.label, group=row.group_name, description=row.description
        )
        for row in rows
    ]


@router.get("/roles", response_model=list[RoleOut])
async def list_roles(
    _: User = Depends(CAN_READ_ROLES),
    session: AsyncSession = Depends(get_session),
) -> list[RoleOut]:
    roles = (
        await session.scalars(
            select(Role).options(selectinload(Role.permission_rows)).order_by(Role.id)
        )
    ).all()
    counts = dict(
        (
            await session.execute(
                select(user_roles.c.role_id, func.count()).group_by(user_roles.c.role_id)
            )
        ).all()
    )
    return [_role_out(role, int(counts.get(role.id, 0))) for role in roles]


@router.post("/roles", response_model=RoleOut, status_code=status.HTTP_201_CREATED)
async def create_role(
    payload: RoleIn,
    actor: User = Depends(CAN_MANAGE_ROLES),
    session: AsyncSession = Depends(get_session),
) -> RoleOut:
    exists = await session.scalar(select(Role.id).where(Role.key == payload.key))
    if exists is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="نقشی با این شناسه از قبل وجود دارد.",
        )

    permissions = await _permission_rows(session, payload.permissions)
    role = Role(
        key=payload.key,
        name=payload.name,
        description=payload.description,
        is_system=False,
    )
    role.permission_rows = permissions
    session.add(role)
    await record_audit(
        session,
        actor=actor,
        action="role.created",
        entity_type="role",
        entity_id=payload.key,
        detail=f"نقش «{payload.name}» با {len(permissions)} مجوز ساخته شد.",
    )
    await session.commit()
    await session.refresh(role)
    return _role_out(role, 0)


@router.patch("/roles/{role_id}", response_model=RoleOut)
async def update_role(
    role_id: int,
    payload: RoleUpdate,
    actor: User = Depends(CAN_MANAGE_ROLES),
    session: AsyncSession = Depends(get_session),
) -> RoleOut:
    role = await _role_or_404(session, role_id)
    if payload.is_active is False and role.is_system:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="نقش‌های سیستمی غیرفعال نمی‌شوند.",
        )

    if payload.name is not None:
        role.name = payload.name
    if payload.description is not None:
        role.description = payload.description
    if payload.is_active is not None:
        role.is_active = payload.is_active

    await record_audit(
        session,
        actor=actor,
        action="role.updated",
        entity_type="role",
        entity_id=role.key,
        detail=f"نقش «{role.name}» ویرایش شد.",
    )
    await session.commit()
    await session.refresh(role)

    counts = dict(
        (
            await session.execute(
                select(user_roles.c.role_id, func.count()).group_by(user_roles.c.role_id)
            )
        ).all()
    )
    return _role_out(role, int(counts.get(role.id, 0)))


@router.put("/roles/{role_id}/permissions", response_model=RoleOut)
async def set_role_permissions(
    role_id: int,
    payload: RolePermissionsIn,
    actor: User = Depends(CAN_MANAGE_ROLES),
    session: AsyncSession = Depends(get_session),
) -> RoleOut:
    role = await _role_or_404(session, role_id)
    if role.key == "super_admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="مجوزهای نقش سیستمی «مدیر سیستم» قابل تغییر نیستند.",
        )

    permissions = await _permission_rows(session, payload.permissions)
    role.permission_rows = permissions
    granted = sorted(item.key for item in permissions)
    await record_audit(
        session,
        actor=actor,
        action="role.permissions.updated",
        entity_type="role",
        entity_id=role.key,
        detail=f"مجوزهای «{role.name}»: {', '.join(granted) if granted else '—'}",
    )
    await session.commit()
    await session.refresh(role)

    counts = dict(
        (
            await session.execute(
                select(user_roles.c.role_id, func.count()).group_by(user_roles.c.role_id)
            )
        ).all()
    )
    return _role_out(role, int(counts.get(role.id, 0)))


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    actor: User = Depends(CAN_MANAGE_ROLES),
    session: AsyncSession = Depends(get_session),
) -> None:
    role = await _role_or_404(session, role_id)
    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="نقش‌های سیستمی قابل حذف نیستند.",
        )
    assigned = int(
        await session.scalar(
            select(func.count()).select_from(user_roles).where(user_roles.c.role_id == role.id)
        )
        or 0
    )
    if assigned:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="این نقش به کاربرانی تخصیص داده شده است و قابل حذف نیست.",
        )

    key = role.key
    await session.delete(role)
    await record_audit(
        session,
        actor=actor,
        action="role.deleted",
        entity_type="role",
        entity_id=key,
        detail=f"نقش «{role.name}» حذف شد.",
    )
    await session.commit()


@router.get("/audit", response_model=list[AuditLogOut])
async def audit_log(
    limit: int = Query(default=50, ge=1, le=AUDIT_LIMIT),
    _: User = Depends(CAN_READ_AUDIT),
    session: AsyncSession = Depends(get_session),
) -> list[AuditLogOut]:
    rows = (
        await session.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(limit))
    ).all()
    return [
        AuditLogOut(
            id=row.id,
            actor_email=row.actor_email,
            action=row.action,
            entity_type=row.entity_type,
            entity_id=row.entity_id,
            detail=row.detail,
            created_at=row.created_at,
        )
        for row in rows
    ]
