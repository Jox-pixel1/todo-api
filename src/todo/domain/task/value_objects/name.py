from dataclasses import dataclass

from todo.domain.common.exceptions import DomainError
from todo.domain.common.value_objects import ValueObject

MAX_TASK_NAME_LENGTH = 30


class TaskNameError(DomainError):
    pass


class EmptyTaskNameError(TaskNameError):
    @property
    def message(self) -> str:
        return "Task name must not be empty"


class TooLongTaskNameError(TaskNameError):
    def __init__(self, name: str) -> None:
        self._name = name

    @property
    def message(self) -> str:
        return f"Task name must be at most {MAX_TASK_NAME_LENGTH} characters; got {len(self._name)}"


@dataclass(frozen=True)
class Name(ValueObject):
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise EmptyTaskNameError

        if len(self.value) > MAX_TASK_NAME_LENGTH:
            raise TooLongTaskNameError(self.value)
