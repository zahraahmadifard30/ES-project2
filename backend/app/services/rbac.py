"""Server-side authorization boundary for RBAC (FEAT-027, ADR-0015).

Every admin endpoint declares the permission it needs; nothing is authorized
by hiding a menu entry in the Vue client.
"""

from __future__ import annotations

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_session
from app.core.permissions import PERMISSION_CATALOG
from app.models import AuditLog, Permission, Role, User, role_permissions, user_roles

DENIED_MESSAGE = "شما مجوز لازم برای این عملیات را ندارید."


async def role_keys_for(session: AsyncSession, user: User) -> list[str]:
    rows = await session.execute(
        select(Role.key)
        .join(user_roles, user_roles.c.role_id == Role.id)
        .where(user_roles.c.user_id == user.id, Role.is_active.is_(True))
        .order_by(Role.id)
    )
    return list(rows.scalars())


async def permission_keys_for(session: AsyncSession, user: User) -> list[str]:
    rows = await session.execute(
        select(Permission.key)
        .distinct()
        .join(role_permissions, role_permissions.c.permission_id == Permission.id)
        .join(Role, Role.id == role_permissions.c.role_id)
        .join(user_roles, user_roles.c.role_id == Role.id)
        .where(user_roles.c.user_id == user.id, Role.is_active.is_(True))
    )
    granted = set(rows.scalars())
    if not granted and user.role == "admin":
        # Bridge for accounts created before roles existed; the seed assigns
        # super_admin explicitly, so this only matters for legacy rows.
        granted = {item["key"] for item in PERMISSION_CATALOG}
    return sorted(granted)


def require_permission(*keys: str):
    """Dependency factory: the caller must hold at least one of ``keys``."""

    async def dependency(
        user: User = Depends(get_current_user),
        session: AsyncSession = Depends(get_session),
    ) -> User:
        granted = set(await permission_keys_for(session, user))
        if not granted.intersection(keys):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=DENIED_MESSAGE)
        return user

    return dependency


async def record_audit(
    session: AsyncSession,
    *,
    actor: User | None,
    action: str,
    entity_type: str,
    entity_id: str | int,
    detail: str = "",
) -> None:
    session.add(
        AuditLog(
            actor_id=actor.id if actor is not None else None,
            actor_email=actor.email if actor is not None else "system",
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            detail=detail,
        )
    )
