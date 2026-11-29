from typing import ClassVar
from uuid import UUID

from todo.domain.common.exceptions import DomainError


class TaskNotInGroupError(DomainError):
    status: ClassVar[int] = 404

    def __init__(self, task_id: UUID, group_id: UUID) -> None:
        self._task_id = task_id
        self._group_id = group_id

    @property
    def message(self) -> str:
        return f"Task {self._task_id} is not in group {self._group_id}"
