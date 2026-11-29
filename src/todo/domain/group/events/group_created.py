from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.domain.common.events import Event


@dataclass(frozen=True)
class GroupCreated(Event):
    group_id: UUID
    user_id: UUID
    name: str
    created_at: datetime
