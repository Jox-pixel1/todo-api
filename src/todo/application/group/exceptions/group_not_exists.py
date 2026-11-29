from typing import ClassVar
from uuid import UUID

from todo.application.common.exceptions import ApplicationError


class GroupNotExistsError(ApplicationError):
    status: ClassVar[int] = 404

    def __init__(self, group_id: UUID) -> None:
        self._group_id = group_id

    @property
    def message(self) -> str:
        return f"Group with ID {self._group_id} does not exist."
