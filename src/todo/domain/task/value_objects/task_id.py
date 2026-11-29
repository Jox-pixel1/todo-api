from dataclasses import dataclass
from typing import Self
from uuid import UUID, uuid7

from todo.domain.common.value_objects import ValueObject


@dataclass(frozen=True)
class TaskID(ValueObject):
    value: UUID

    @classmethod
    def create(cls) -> Self:
        return cls(uuid7())
