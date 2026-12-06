"""Admin console endpoints (FEAT-006 book CRUD, FEAT-012 user management)."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_admin
from app.core.database import get_session
from app.models import Book, Favorite, LibraryItem, Order, OrderItem, User
from app.schemas import (
    AdminBookIn,
    AdminBookUpdate,
    AdminOrderOut,
    AdminStatsOut,
    AdminUserOut,
    AdminUserUpdate,
    BookOut,
    BookPage,
)
from app.services.search import normalize_text, search_tokens

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(get_current_admin)])

RECENT_ORDER_LIMIT = 5


def _build_content(description: str, sample: str, toc: list[str]) -> str:
    paragraphs = [part for part in (sample, description) if part]
    for chapter in toc:
        paragraphs.append(f"{chapter}\\n\\n{description}" if description else chapter)
    return "\\n\\n".join(paragraphs)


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


def _user_out(user: User, library_count: int, order_count: int) -> AdminUserOut:
    return AdminUserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        library_count=library_count,
        order_count=order_count,
    )


@router.get("/stats", response_model=AdminStatsOut)
async def stats(session: AsyncSession = Depends(get_session)) -> AdminStatsOut:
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
    payload: AdminBookIn, session: AsyncSession = Depends(get_session)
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
    await session.commit()
    await session.refresh(book)
    return BookOut.model_validate(book)


@router.put("/books/{book_id}", response_model=BookOut)
async def update_book(
    book_id: str, payload: AdminBookUpdate, session: AsyncSession = Depends(get_session)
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

    await session.commit()
    await session.refresh(book)
    return BookOut.model_validate(book)


@router.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: str, session: AsyncSession = Depends(get_session)) -> None:
    book = await _book_or_404(session, book_id)
    ordered = await session.scalar(select(OrderItem.id).where(OrderItem.book_id == book_id))
    if ordered is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="این کتاب در سفارش‌ها ثبت شده است و قابل حذف نیست.",
        )

    await session.execute(delete(Favorite).where(Favorite.book_id == book_id))
    await session.execute(delete(LibraryItem).where(LibraryItem.book_id == book_id))
    await session.delete(book)
    await session.commit()


@router.get("/users", response_model=list[AdminUserOut])
async def list_users(session: AsyncSession = Depends(get_session)) -> list[AdminUserOut]:
    library_counts, order_counts = await _activity_counts(session)
    users = (await session.scalars(select(User).order_by(User.id))).all()
    return [
        _user_out(user, library_counts.get(user.id, 0), order_counts.get(user.id, 0))
        for user in users
    ]


@router.patch("/users/{user_id}", response_model=AdminUserOut)
async def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    admin: User = Depends(get_current_admin),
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
    if payload.is_active is not None:
        user.is_active = payload.is_active
    await session.commit()
    await session.refresh(user)

    library_counts, order_counts = await _activity_counts(session)
    return _user_out(user, library_counts.get(user.id, 0), order_counts.get(user.id, 0))
