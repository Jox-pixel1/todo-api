from typing import ClassVar
from uuid import UUID

from todo.application.common.exceptions import ApplicationError


class TaskNotExistsError(ApplicationError):
    status: ClassVar[int] = 404

    def __init__(self, task_id: UUID) -> None:
        self._task_id = task_id

    @property
    def message(self) -> str:
        return f"Task with ID {self._task_id} does not exist."
