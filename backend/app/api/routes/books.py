from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_optional_user
from app.core.database import get_session
from app.models import Book, Favorite, LibraryItem, User
from app.schemas import (
    BookDetailOut,
    BookOut,
    BookPage,
    HomeOut,
    HomeSectionOut,
    PriceFilter,
)
from app.services.search import search_tokens

router = APIRouter(prefix="/books", tags=["books"])
home_router = APIRouter(tags=["home"])

CATEGORIES = ["رمان", "روانشناسی", "علمی", "کودک", "مجلات"]


def _filtered(query: str | None, category: str | None, price: PriceFilter) -> Select:
    statement = select(Book)
    if category and category != "all":
        statement = statement.where(Book.category == category)
    if price == "free":
        statement = statement.where(Book.price == 0)
    elif price == "paid":
        statement = statement.where(Book.price > 0)
    for token in search_tokens(query):
        statement = statement.where(Book.search_text.contains(token))
    return statement


@router.get("", response_model=BookPage)
async def list_books(
    q: str | None = Query(default=None, max_length=120),
    category: str | None = Query(default=None, max_length=40),
    price: PriceFilter = Query(default="all"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50, alias="pageSize"),
    session: AsyncSession = Depends(get_session),
) -> BookPage:
    statement = _filtered(q, category, price)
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


@router.get("/{book_id}", response_model=BookDetailOut)
async def get_book(
    book_id: str,
    user: User | None = Depends(get_optional_user),
    session: AsyncSession = Depends(get_session),
) -> BookDetailOut:
    book = await session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کتاب پیدا نشد.")

    owned = False
    favorite = False
    if user is not None:
        owned = (
            await session.scalar(
                select(LibraryItem.id).where(
                    LibraryItem.user_id == user.id, LibraryItem.book_id == book.id
                )
            )
        ) is not None
        favorite = (
            await session.scalar(
                select(Favorite.id).where(Favorite.user_id == user.id, Favorite.book_id == book.id)
            )
        ) is not None

    detail = BookDetailOut.model_validate(book)
    detail.is_owned = owned
    detail.is_favorite = favorite
    # Free books are readable without a purchase; paid ones unlock on ownership.
    detail.content = book.content if (owned or book.price == 0) else None
    return detail


@home_router.get("/home", response_model=HomeOut)
async def home(session: AsyncSession = Depends(get_session)) -> HomeOut:
    rows = (await session.scalars(select(Book).order_by(Book.created_at, Book.id))).all()
    books = [BookOut.model_validate(book) for book in rows]

    def pick(predicate) -> list[BookOut]:
        return [book for book in books if predicate(book)]

    sections = [
        HomeSectionOut(id="new", title="تازه‌ها", books=pick(lambda book: book.is_new)),
        HomeSectionOut(
            id="bestsellers", title="پرفروش‌ها", books=pick(lambda book: book.is_bestseller)
        ),
        HomeSectionOut(
            id="discounted",
            title="تخفیف‌دار",
            books=pick(lambda book: bool(book.discount_percent)),
        ),
        HomeSectionOut(
            id="offers", title="پیشنهاد ویژه", books=pick(lambda book: book.is_special_offer)
        ),
    ]
    return HomeOut(sections=sections)


@home_router.get("/categories", response_model=list[str])
async def categories() -> list[str]:
    return CATEGORIES
