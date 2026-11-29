from dataclasses import dataclass
from uuid import UUID

from todo.domain.common.value_objects import ValueObject


@dataclass(frozen=True)
class GroupID(ValueObject):
    value: UUID
