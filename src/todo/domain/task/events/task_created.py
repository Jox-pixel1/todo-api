from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.domain.common.events import Event

@dataclass(frozen=True)
class TaskCreated(Event):
    task_id: UUID
    user_id: UUID
    name: str
    description: str
    priority: str
    status: str
    deadline: datetime | None
    created_at: datetime
