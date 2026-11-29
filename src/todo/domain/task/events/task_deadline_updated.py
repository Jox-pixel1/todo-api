from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.domain.common.events import Event


@dataclass(frozen=True)
class TaskDeadlineUpdated(Event):
    task_id: UUID
    deadline: datetime | None
