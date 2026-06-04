from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import StatsOut, UserOut
from app.storage import TaskStore

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=StatsOut)
def statistics(
    _: Annotated[UserOut, Depends(require_admin)],
    store: Annotated[TaskStore, Depends(get_storage)],
) -> StatsOut:
    return StatsOut(**store.aggregate_stats())


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def force_delete(
    task_id: int,
    _: Annotated[UserOut, Depends(require_admin)],
    store: Annotated[TaskStore, Depends(get_storage)],
) -> Response:
    if not store.remove(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
