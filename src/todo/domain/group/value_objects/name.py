from dataclasses import dataclass

from todo.domain.common.exceptions import DomainError
from todo.domain.common.value_objects import ValueObject

MAX_GROUP_NAME_LENGTH = 50


class GroupNameError(DomainError):
    pass


class EmptyGroupNameError(GroupNameError):
    @property
    def message(self) -> str:
        return "Group name must not be empty"


class TooLongGroupNameError(GroupNameError):
    def __init__(self, name: str) -> None:
        self._name = name

    @property
    def message(self) -> str:
        return f"Group name must be at most {MAX_GROUP_NAME_LENGTH} characters; got {len(self._name)}"


@dataclass(frozen=True)
class GroupName(ValueObject):
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise EmptyGroupNameError

        if len(self.value) > MAX_GROUP_NAME_LENGTH:
            raise TooLongGroupNameError(self.value)
