from dataclasses import dataclass
from datetime import datetime

from todo.domain.common.exceptions import DomainError
from todo.domain.common.value_objects import ValueObject


class DeadlineError(DomainError):
    pass


class NaiveDeadlineError(DeadlineError):
    @property
    def message(self) -> str:
        return "Deadline must contain timezone information"


class DeadlineInPastError(DeadlineError):
    def __init__(self, deadline: datetime) -> None:
        self._deadline = deadline

    @property
    def message(self) -> str:
        return f"Deadline must be in the future; got {self._deadline.isoformat()}"


@dataclass(frozen=True)
class Deadline(ValueObject):
    value: datetime

    def __post_init__(self) -> None:
        if self.value.tzinfo is None:
            raise NaiveDeadlineError

    def is_passed(self, now: datetime) -> bool:
        return self.value <= now

    def ensure_in_future(self, now: datetime) -> None:
        if self.is_passed(now):
            raise DeadlineInPastError(self.value)
