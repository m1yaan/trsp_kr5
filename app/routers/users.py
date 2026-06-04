from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.schemas import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def profile(user: Annotated[UserOut, Depends(get_current_user)]) -> UserOut:
    return user


@router.get("/{user_id}", response_model=UserOut)
def lookup(
    user_id: int,
    _: Annotated[UserOut, Depends(get_current_user)],
) -> UserOut:
    if user_id < 1:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return UserOut(id=user_id, role="user")
