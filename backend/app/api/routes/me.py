from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_session
from app.models import (
    Book,
    Favorite,
    LibraryItem,
    Order,
    OrderItem,
    User,
    Wallet,
    WalletTransaction,
    utcnow,
)
from app.schemas import (
    BookContentOut,
    BookOut,
    FavoriteRequest,
    LibraryItemOut,
    OrderOut,
    ProgressRequest,
    PurchaseRequest,
    PurchaseResponse,
    TopUpRequest,
    WalletOut,
    WalletTransactionOut,
)

router = APIRouter(prefix="/me", tags=["me"])


async def _wallet_for(session: AsyncSession, user: User) -> Wallet:
    wallet = await session.scalar(select(Wallet).where(Wallet.user_id == user.id))
    if wallet is None:
        wallet = Wallet(user_id=user.id, balance=0)
        session.add(wallet)
        await session.commit()
        await session.refresh(wallet)
    return wallet


def _wallet_out(wallet: Wallet, transactions: list[WalletTransaction]) -> WalletOut:
    return WalletOut(
        balance=wallet.balance,
        transactions=[
            WalletTransactionOut(
                id=item.id, title=item.title, amount=item.amount, created_at=item.created_at
            )
            for item in transactions
        ],
    )


def _order_out(order: Order, book_ids: list[str]) -> OrderOut:
    return OrderOut(
        id=order.id,
        code=f"ORD-{1000 + order.id}",
        total=order.total,
        status=order.status,
        created_at=order.created_at,
        book_ids=book_ids,
    )


@router.get("/library", response_model=list[LibraryItemOut])
async def my_library(
    user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)
) -> list[LibraryItemOut]:
    rows = (
        await session.scalars(
            select(LibraryItem)
            .where(LibraryItem.user_id == user.id)
            .options(selectinload(LibraryItem.book))
            .order_by(LibraryItem.purchased_at.desc())
        )
    ).all()
    return [
        LibraryItemOut(
            book_id=item.book_id,
            progress=item.progress,
            purchased_at=item.purchased_at,
            last_read_at=item.last_read_at,
            book=BookOut.model_validate(item.book),
        )
        for item in rows
    ]


@router.get("/favorites", response_model=list[BookOut])
async def my_favorites(
    user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)
) -> list[BookOut]:
    rows = (
        await session.scalars(
            select(Favorite)
            .where(Favorite.user_id == user.id)
            .options(selectinload(Favorite.book))
            .order_by(Favorite.created_at.desc())
        )
    ).all()
    return [BookOut.model_validate(row.book) for row in rows]


@router.post("/favorites", response_model=BookOut, status_code=status.HTTP_201_CREATED)
async def add_favorite(
    payload: FavoriteRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> BookOut:
    book = await session.get(Book, payload.book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کتاب پیدا نشد.")

    existing = await session.scalar(
        select(Favorite).where(Favorite.user_id == user.id, Favorite.book_id == payload.book_id)
    )
    if existing is None:
        session.add(Favorite(user_id=user.id, book_id=payload.book_id))
        await session.commit()
    return BookOut.model_validate(book)


@router.delete("/favorites/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_favorite(
    book_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    favorite = await session.scalar(
        select(Favorite).where(Favorite.user_id == user.id, Favorite.book_id == book_id)
    )
    if favorite is not None:
        await session.delete(favorite)
        await session.commit()


@router.get("/wallet", response_model=WalletOut)
async def my_wallet(
    user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)
) -> WalletOut:
    wallet = await _wallet_for(session, user)
    transactions = (
        await session.scalars(
            select(WalletTransaction)
            .where(WalletTransaction.wallet_id == wallet.id)
            .order_by(WalletTransaction.id.desc())
        )
    ).all()
    return _wallet_out(wallet, list(transactions))


@router.post("/wallet/topup", response_model=WalletOut)
async def top_up(
    payload: TopUpRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> WalletOut:
    wallet = await _wallet_for(session, user)
    wallet.balance += payload.amount
    session.add(WalletTransaction(wallet_id=wallet.id, title="شارژ کیف پول", amount=payload.amount))
    await session.commit()
    await session.refresh(wallet)
    transactions = (
        await session.scalars(
            select(WalletTransaction)
            .where(WalletTransaction.wallet_id == wallet.id)
            .order_by(WalletTransaction.id.desc())
        )
    ).all()
    return _wallet_out(wallet, list(transactions))


@router.get("/orders", response_model=list[OrderOut])
async def my_orders(
    user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)
) -> list[OrderOut]:
    rows = (
        await session.scalars(
            select(Order)
            .where(Order.user_id == user.id)
            .options(selectinload(Order.items))
            .order_by(Order.id.desc())
        )
    ).all()
    return [_order_out(order, [item.book_id for item in order.items]) for order in rows]


@router.post("/orders", response_model=PurchaseResponse, status_code=status.HTTP_201_CREATED)
async def purchase(
    payload: PurchaseRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> PurchaseResponse:
    wanted = list(dict.fromkeys(payload.book_ids))
    books = (await session.scalars(select(Book).where(Book.id.in_(wanted)))).all()
    if len(books) != len(wanted):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کتاب پیدا نشد.")

    owned = set(
        (
            await session.scalars(
                select(LibraryItem.book_id).where(
                    LibraryItem.user_id == user.id, LibraryItem.book_id.in_(wanted)
                )
            )
        ).all()
    )
    if owned:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="این کتاب قبلاً خریداری شده است.",
        )

    by_id = {book.id: book for book in books}
    ordered = [by_id[book_id] for book_id in wanted]
    total = sum(book.final_price() for book in ordered)

    wallet = await _wallet_for(session, user)
    if wallet.balance < total:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="موجودی کیف پول کافی نیست. ابتدا کیف پول را شارژ کنید.",
        )

    wallet.balance -= total
    if total > 0:
        titles = "، ".join(book.title for book in ordered)
        session.add(WalletTransaction(wallet_id=wallet.id, title=f"خرید «{titles}»", amount=-total))

    order = Order(user_id=user.id, total=total, status="paid")
    order.items = [OrderItem(book_id=book.id, price=book.final_price()) for book in ordered]
    session.add(order)
    for book in ordered:
        session.add(LibraryItem(user_id=user.id, book_id=book.id, progress=0))

    await session.commit()
    await session.refresh(order)
    await session.refresh(wallet)

    return PurchaseResponse(order=_order_out(order, wanted), balance=wallet.balance)


@router.put("/library/{book_id}/progress", response_model=LibraryItemOut)
async def update_progress(
    book_id: str,
    payload: ProgressRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> LibraryItemOut:
    item = await session.scalar(
        select(LibraryItem)
        .where(LibraryItem.user_id == user.id, LibraryItem.book_id == book_id)
        .options(selectinload(LibraryItem.book))
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="این کتاب در کتابخانهٔ شما نیست.",
        )
    item.progress = payload.progress
    item.last_read_at = utcnow()
    await session.commit()
    await session.refresh(item)

    return LibraryItemOut(
        book_id=item.book_id,
        progress=item.progress,
        purchased_at=item.purchased_at,
        last_read_at=item.last_read_at,
        book=BookOut.model_validate(item.book),
    )


@router.get("/books/{book_id}/content", response_model=BookContentOut)
async def read_book(
    book_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> BookContentOut:
    book = await session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="کتاب پیدا نشد.")

    item = await session.scalar(
        select(LibraryItem).where(LibraryItem.user_id == user.id, LibraryItem.book_id == book_id)
    )
    if item is None and book.price > 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="برای خواندن این کتاب باید آن را خریداری کنید.",
        )

    return BookContentOut(
        book_id=book.id,
        title=book.title,
        content=book.content,
        progress=item.progress if item is not None else 0,
    )
