from app.schemas import TaskIn, TaskOut, TaskStatus


class TaskStore:
    def __init__(self) -> None:
        self._items: dict[int, TaskOut] = {}
        self._counter = 1

    def insert(self, body: TaskIn, owner_id: int) -> TaskOut:
        record = TaskOut(
            id=self._counter,
            title=body.title,
            description=body.description,
            status=body.status,
            priority=body.priority,
            owner_id=owner_id,
        )
        self._items[self._counter] = record
        self._counter += 1
        return record

    def fetch_for_user(
        self,
        owner_id: int,
        status: TaskStatus | None = None,
        min_priority: int | None = None,
    ) -> list[TaskOut]:
        rows = [t for t in self._items.values() if t.owner_id == owner_id]
        if status is not None:
            rows = [t for t in rows if t.status == status]
        if min_priority is not None:
            rows = [t for t in rows if t.priority >= min_priority]
        return rows

    def by_id(self, task_id: int) -> TaskOut | None:
        return self._items.get(task_id)

    def set_status(self, task_id: int, status: TaskStatus) -> TaskOut | None:
        row = self._items.get(task_id)
        if row is None:
            return None
        patched = row.model_copy(update={"status": status})
        self._items[task_id] = patched
        return patched

    def remove(self, task_id: int) -> bool:
        if task_id not in self._items:
            return False
        del self._items[task_id]
        return True

    def all_rows(self) -> list[TaskOut]:
        return list(self._items.values())

    def aggregate_stats(self) -> dict[str, int | dict[str, int]]:
        counts = {"todo": 0, "in_progress": 0, "done": 0}
        for row in self._items.values():
            counts[row.status] += 1
        return {"total_tasks": len(self._items), "by_status": counts}

    def reset(self) -> None:
        self._items.clear()
        self._counter = 1


task_store = TaskStore()
