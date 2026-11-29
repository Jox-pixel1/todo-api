from dataclasses import dataclass
from uuid import UUID

from todo.domain.common.events import Event


@dataclass(frozen=True)
class GroupRenamed(Event):
    group_id: UUID
    name: str
