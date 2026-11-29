from dataclasses import asdict
from datetime import datetime
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from todo.application.task.dto import TaskDTO, TasksDTO
from todo.domain.task.value_objects import Priority, TaskStatus
from todo.domain.task.value_objects.description import MAX_DESCRIPTION_LENGTH
from todo.domain.task.value_objects.name import MAX_TASK_NAME_LENGTH

from .common import PaginationResponse


class CreateTaskRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "0196c1a2-0000-7000-8000-000000000001",
                "name": "Buy milk",
                "description": "2 litres, lactose free",
                "priority": "MEDIUM",
                "deadline": "2030-01-01T12:00:00Z",
                "group_id": None,
            }
        }
    )

    user_id: UUID
    name: str = Field(min_length=1, max_length=MAX_TASK_NAME_LENGTH)
    description: str = Field(default="", max_length=MAX_DESCRIPTION_LENGTH)
    priority: Priority = Priority.MEDIUM
    deadline: AwareDatetime | None = None
    group_id: UUID | None = None


class UpdateTaskRequest(BaseModel):
    """Partial update: only the fields present in the body are changed. `deadline: null` removes the deadline."""

    model_config = ConfigDict(json_schema_extra={"example": {"name": "Buy oat milk", "priority": "HIGH"}})

    name: str | None = Field(default=None, min_length=1, max_length=MAX_TASK_NAME_LENGTH)
    description: str | None = Field(default=None, max_length=MAX_DESCRIPTION_LENGTH)
    priority: Priority | None = None
    deadline: AwareDatetime | None = None


class TaskResponse(BaseModel):
    task_id: UUID
    user_id: UUID
    group_id: UUID | None
    name: str
    description: str
    status: TaskStatus
    priority: Priority
    deadline: datetime | None
    created_at: datetime
    completed_at: datetime | None

    @classmethod
    def from_dto(cls, dto: TaskDTO) -> TaskResponse:
        return cls.model_validate(asdict(dto))


class TasksResponse(BaseModel):
    data: list[TaskResponse]
    pagination: PaginationResponse

    @classmethod
    def from_dto(cls, dto: TasksDTO) -> TasksResponse:
        return cls(
            data=[TaskResponse.from_dto(task) for task in dto.data],
            pagination=PaginationResponse.from_result(dto.pagination),
        )
