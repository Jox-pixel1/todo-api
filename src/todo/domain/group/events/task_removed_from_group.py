from dataclasses import dataclass
from uuid import UUID

from todo.domain.common.events import Event


@dataclass(frozen=True)
class TaskRemovedFromGroup(Event):
    group_id: UUID
    task_id: UUID
