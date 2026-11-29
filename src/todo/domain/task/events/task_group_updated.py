from dataclasses import dataclass
from uuid import UUID

from todo.domain.common.events import Event


@dataclass(frozen=True)
class TaskGroupUpdated(Event):
    task_id: UUID
    group_id: UUID | None
