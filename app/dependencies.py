from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from app.schemas import UserOut
from app.storage import TaskStore, task_store


def get_storage() -> TaskStore:
    return task_store


def _read_user_id(raw: str | None) -> int:
    if raw is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header is required",
        )
    try:
        return int(raw)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id must be an integer",
        )


def get_current_user(
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
    x_user_role: Annotated[str | None, Header(alias="X-User-Role")] = None,
) -> UserOut:
    uid = _read_user_id(x_user_id)
    role = x_user_role if x_user_role else "user"
    return UserOut(id=uid, role=role)


def require_admin(
    user: Annotated[UserOut, Depends(get_current_user)],
) -> UserOut:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required",
        )
    return user
