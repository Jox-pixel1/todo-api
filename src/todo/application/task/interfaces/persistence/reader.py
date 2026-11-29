from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from todo.application.common.pagination import Empty, Pagination
from todo.application.task.dto import TaskDTO, TasksDTO
from todo.domain.task.value_objects import Priority, TaskStatus


@dataclass(frozen=True)
class TaskFilters:
    user_id: UUID | Empty = Empty.UNSET
    group_id: UUID | Empty = Empty.UNSET
    status: TaskStatus | Empty = Empty.UNSET
    priority: Priority | Empty = Empty.UNSET


class TaskReader(Protocol):
    async def get_task_by_id(self, task_id: UUID) -> TaskDTO | None:
        raise NotImplementedError

    async def get_tasks(self, filters: TaskFilters, pagination: Pagination) -> TasksDTO:
        raise NotImplementedError
