from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.application.common.dto import DTO
from todo.application.common.pagination import PaginatedItemsDTO


@dataclass(frozen=True)
class TaskDTO(DTO):
    task_id: UUID
    user_id: UUID
    group_id: UUID | None
    name: str
    description: str
    status: str
    priority: str
    deadline: datetime | None
    created_at: datetime
    completed_at: datetime | None


type TasksDTO = PaginatedItemsDTO[TaskDTO]
