from typing import ClassVar
from uuid import UUID

from todo.domain.common.exceptions import DomainError


class ForeignTaskError(DomainError):
    status: ClassVar[int] = 403

    def __init__(self, task_id: UUID, group_id: UUID) -> None:
        self._task_id = task_id
        self._group_id = group_id

    @property
    def message(self) -> str:
        return f"Task {self._task_id} belongs to another user and cannot be added to group {self._group_id}"
