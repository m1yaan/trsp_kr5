from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskIn, TaskOut, TaskStatus, StatusPatch, UserOut
from app.storage import TaskStore

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _owned_or_404(store: TaskStore, task_id: int, user_id: int) -> TaskOut:
    row = store.by_id(task_id)
    if row is None or row.owner_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return row


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def add_task(
    body: TaskIn,
    user: Annotated[UserOut, Depends(get_current_user)],
    store: Annotated[TaskStore, Depends(get_storage)],
) -> TaskOut:
    return store.insert(body, user.id)


@router.get("", response_model=list[TaskOut])
def my_tasks(
    user: Annotated[UserOut, Depends(get_current_user)],
    store: Annotated[TaskStore, Depends(get_storage)],
    status: TaskStatus | None = Query(default=None),
    min_priority: int | None = Query(default=None, ge=1, le=5),
) -> list[TaskOut]:
    return store.fetch_for_user(user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskOut)
def one_task(
    task_id: int,
    user: Annotated[UserOut, Depends(get_current_user)],
    store: Annotated[TaskStore, Depends(get_storage)],
) -> TaskOut:
    return _owned_or_404(store, task_id, user.id)


@router.patch("/{task_id}/status", response_model=TaskOut)
def patch_status(
    task_id: int,
    body: StatusPatch,
    user: Annotated[UserOut, Depends(get_current_user)],
    store: Annotated[TaskStore, Depends(get_storage)],
) -> TaskOut:
    _owned_or_404(store, task_id, user.id)
    updated = store.set_status(task_id, body.status)
    assert updated is not None
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def drop_task(
    task_id: int,
    user: Annotated[UserOut, Depends(get_current_user)],
    store: Annotated[TaskStore, Depends(get_storage)],
) -> Response:
    _owned_or_404(store, task_id, user.id)
    store.remove(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
