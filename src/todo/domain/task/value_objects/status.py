from enum import StrEnum

from todo.domain.common.exceptions import DomainError


class TaskStatusError(DomainError):
    pass


class InvalidStatusTransitionError(TaskStatusError):
    def __init__(self, current: str, target: str) -> None:
        self._current = current
        self._target = target

    @property
    def message(self) -> str:
        return f"Invalid task status transition: {self._current} -> {self._target}"


class TaskStatus(StrEnum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    EXPIRED = "EXPIRED"
    CANCELED = "CANCELED"

    @classmethod
    def create(cls) -> TaskStatus:
        return cls.PENDING

    def complete(self) -> TaskStatus:
        return self._to(TaskStatus.COMPLETED)

    def expire(self) -> TaskStatus:
        return self._to(TaskStatus.EXPIRED)

    def cancel(self) -> TaskStatus:
        return self._to(TaskStatus.CANCELED)

    @property
    def is_pending(self) -> bool:
        return self is TaskStatus.PENDING

    def _to(self, status: TaskStatus) -> TaskStatus:
        if self is not TaskStatus.PENDING:
            raise InvalidStatusTransitionError(self.value, status.value)

        return status
