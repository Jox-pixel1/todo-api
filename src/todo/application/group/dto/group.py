from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.application.common.dto import DTO
from todo.application.common.pagination import PaginatedItemsDTO


@dataclass(frozen=True)
class GroupDTO(DTO):
    group_id: UUID
    user_id: UUID
    name: str
    created_at: datetime
    task_ids: list[UUID]


type GroupsDTO = PaginatedItemsDTO[GroupDTO]
