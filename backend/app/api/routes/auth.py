from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_session
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User, Wallet
from app.schemas import AuthResponse, LoginRequest, RegisterRequest, UserOut
from app.services.rbac import permission_keys_for, role_keys_for

router = APIRouter(prefix="/auth", tags=["auth"])


async def build_user_out(session: AsyncSession, user: User) -> UserOut:
    """Attach the RBAC picture so the Vue panel can build its menus."""
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        created_at=user.created_at,
        roles=await role_keys_for(session, user),
        permissions=await permission_keys_for(session, user),
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest, session: AsyncSession = Depends(get_session)
) -> AuthResponse:
    email = payload.email.strip().lower()
    existing = await session.scalar(select(User.id).where(User.email == email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="این ایمیل قبلاً ثبت شده است.",
        )

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role="user",
    )
    user.wallet = Wallet(balance=0)
    session.add(user)
    await session.commit()
    await session.refresh(user)

    return AuthResponse(
        access_token=create_access_token(user.id),
        user=await build_user_out(session, user),
    )


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest, session: AsyncSession = Depends(get_session)
) -> AuthResponse:
    email = payload.email.strip().lower()
    user = await session.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ایمیل یا رمز عبور نادرست است.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="این حساب غیرفعال شده است.",
        )

    return AuthResponse(
        access_token=create_access_token(user.id),
        user=await build_user_out(session, user),
    )


@router.get("/me", response_model=UserOut)
async def me(
    user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)
) -> UserOut:
    return await build_user_out(session, user)
