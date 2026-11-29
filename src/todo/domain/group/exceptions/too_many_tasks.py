from typing import ClassVar
from uuid import UUID

from todo.domain.common.exceptions import DomainError


class TooManyTasksInGroupError(DomainError):
    status: ClassVar[int] = 409

    def __init__(self, group_id: UUID, limit: int) -> None:
        self._group_id = group_id
        self._limit = limit

    @property
    def message(self) -> str:
        return f"Group {self._group_id} already contains the maximum of {self._limit} tasks"
