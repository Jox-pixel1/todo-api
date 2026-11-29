from dataclasses import dataclass
from uuid import UUID

from todo.domain.common.events import Event


@dataclass(frozen=True)
class TaskStatusUpdated(Event):
    task_id: UUID
    status: str
