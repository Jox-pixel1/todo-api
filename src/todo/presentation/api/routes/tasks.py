from typing import Annotated, Any
from uuid import UUID

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Query, Response, status

from todo.application.common.mediator import Mediator
from todo.application.common.pagination import Empty
from todo.application.task.commands import (
    CancelTaskCommand,
    CompleteTaskCommand,
    CreateTaskCommand,
    DeleteTaskCommand,
    UpdateTaskCommand,
)
from todo.application.task.interfaces.persistence import TaskFilters
from todo.application.task.queries import GetTaskByIdQuery, GetTasksQuery
from todo.domain.task.value_objects import Priority, TaskStatus
from todo.presentation.api.schemas import (
    CreateTaskRequest,
    ErrorResponse,
    PaginationParams,
    TaskResponse,
    TasksResponse,
    UpdateTaskRequest,
)

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"], route_class=DishkaRoute)

NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorResponse}}
UNPROCESSABLE: dict[int | str, dict[str, Any]] = {422: {"model": ErrorResponse}}


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=TaskResponse,
    responses={**NOT_FOUND, **UNPROCESSABLE, 403: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    summary="Create a task (optionally straight into a group)",
)
async def create_task(body: CreateTaskRequest, mediator: FromDishka[Mediator]) -> TaskResponse:
    task_id = await mediator.send(
        CreateTaskCommand(
            user_id=body.user_id,
            name=body.name,
            description=body.description,
            priority=body.priority,
            deadline=body.deadline,
            group_id=body.group_id,
        )
    )
    return TaskResponse.from_dto(await mediator.send(GetTaskByIdQuery(task_id=task_id)))


@router.get("", response_model=TasksResponse, summary="List tasks")
async def get_tasks(
    mediator: FromDishka[Mediator],
    pagination: Annotated[PaginationParams, Query()],
    user_id: UUID | None = None,
    group_id: UUID | None = None,
    task_status: Annotated[TaskStatus | None, Query(alias="status")] = None,
    priority: Priority | None = None,
) -> TasksResponse:
    filters = TaskFilters(
        user_id=user_id if user_id is not None else Empty.UNSET,
        group_id=group_id if group_id is not None else Empty.UNSET,
        status=task_status if task_status is not None else Empty.UNSET,
        priority=priority if priority is not None else Empty.UNSET,
    )
    result = await mediator.send(GetTasksQuery(filters=filters, pagination=pagination.to_pagination()))
    return TasksResponse.from_dto(result)


@router.get("/{task_id}", response_model=TaskResponse, responses=NOT_FOUND, summary="Get a task")
async def get_task(task_id: UUID, mediator: FromDishka[Mediator]) -> TaskResponse:
    return TaskResponse.from_dto(await mediator.send(GetTaskByIdQuery(task_id=task_id)))


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    responses={**NOT_FOUND, **UNPROCESSABLE},
    summary="Update task fields",
)
async def update_task(task_id: UUID, body: UpdateTaskRequest, mediator: FromDishka[Mediator]) -> TaskResponse:
    fields = body.model_dump(exclude_unset=True)

    for field in ("name", "description", "priority"):
        if field in fields and fields[field] is None:
            fields.pop(field)

    await mediator.send(UpdateTaskCommand(task_id=task_id, **fields))
    return TaskResponse.from_dto(await mediator.send(GetTaskByIdQuery(task_id=task_id)))


@router.post(
    "/{task_id}/complete",
    response_model=TaskResponse,
    responses={**NOT_FOUND, **UNPROCESSABLE},
    summary="Mark a task as completed",
)
async def complete_task(task_id: UUID, mediator: FromDishka[Mediator]) -> TaskResponse:
    await mediator.send(CompleteTaskCommand(task_id=task_id))
    return TaskResponse.from_dto(await mediator.send(GetTaskByIdQuery(task_id=task_id)))


@router.post(
    "/{task_id}/cancel",
    response_model=TaskResponse,
    responses={**NOT_FOUND, **UNPROCESSABLE},
    summary="Cancel a task",
)
async def cancel_task(task_id: UUID, mediator: FromDishka[Mediator]) -> TaskResponse:
    await mediator.send(CancelTaskCommand(task_id=task_id))
    return TaskResponse.from_dto(await mediator.send(GetTaskByIdQuery(task_id=task_id)))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND, summary="Delete a task")
async def delete_task(task_id: UUID, mediator: FromDishka[Mediator]) -> Response:
    await mediator.send(DeleteTaskCommand(task_id=task_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
