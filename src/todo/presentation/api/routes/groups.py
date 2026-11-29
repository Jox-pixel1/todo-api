from typing import Annotated, Any
from uuid import UUID

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Query, Response, status

from todo.application.common.mediator import Mediator
from todo.application.common.pagination import Empty
from todo.application.group.commands import (
    AddTaskToGroupCommand,
    CreateGroupCommand,
    DeleteGroupCommand,
    RemoveTaskFromGroupCommand,
    RenameGroupCommand,
)
from todo.application.group.interfaces.persistence import GroupFilters
from todo.application.group.queries import GetGroupByIdQuery, GetGroupsQuery
from todo.presentation.api.schemas import (
    CreateGroupRequest,
    ErrorResponse,
    GroupResponse,
    GroupsResponse,
    PaginationParams,
    RenameGroupRequest,
)

router = APIRouter(prefix="/api/v1/groups", tags=["groups"], route_class=DishkaRoute)

NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorResponse}}
UNPROCESSABLE: dict[int | str, dict[str, Any]] = {422: {"model": ErrorResponse}}


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=GroupResponse,
    responses=UNPROCESSABLE,
    summary="Create a group",
)
async def create_group(body: CreateGroupRequest, mediator: FromDishka[Mediator]) -> GroupResponse:
    group_id = await mediator.send(CreateGroupCommand(user_id=body.user_id, name=body.name))
    return GroupResponse.from_dto(await mediator.send(GetGroupByIdQuery(group_id=group_id)))


@router.get("", response_model=GroupsResponse, summary="List groups")
async def get_groups(
    mediator: FromDishka[Mediator],
    pagination: Annotated[PaginationParams, Query()],
    user_id: UUID | None = None,
) -> GroupsResponse:
    filters = GroupFilters(user_id=user_id if user_id is not None else Empty.UNSET)
    result = await mediator.send(GetGroupsQuery(filters=filters, pagination=pagination.to_pagination()))
    return GroupsResponse.from_dto(result)


@router.get("/{group_id}", response_model=GroupResponse, responses=NOT_FOUND, summary="Get a group")
async def get_group(group_id: UUID, mediator: FromDishka[Mediator]) -> GroupResponse:
    return GroupResponse.from_dto(await mediator.send(GetGroupByIdQuery(group_id=group_id)))


@router.patch(
    "/{group_id}",
    response_model=GroupResponse,
    responses={**NOT_FOUND, **UNPROCESSABLE},
    summary="Rename a group",
)
async def rename_group(group_id: UUID, body: RenameGroupRequest, mediator: FromDishka[Mediator]) -> GroupResponse:
    await mediator.send(RenameGroupCommand(group_id=group_id, name=body.name))
    return GroupResponse.from_dto(await mediator.send(GetGroupByIdQuery(group_id=group_id)))


@router.delete(
    "/{group_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    summary="Delete a group (its tasks are kept and detached)",
)
async def delete_group(group_id: UUID, mediator: FromDishka[Mediator]) -> Response:
    await mediator.send(DeleteGroupCommand(group_id=group_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{group_id}/tasks/{task_id}",
    response_model=GroupResponse,
    responses={**NOT_FOUND, 403: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    summary="Add a task to a group (max 10 tasks per group)",
)
async def add_task_to_group(group_id: UUID, task_id: UUID, mediator: FromDishka[Mediator]) -> GroupResponse:
    await mediator.send(AddTaskToGroupCommand(group_id=group_id, task_id=task_id))
    return GroupResponse.from_dto(await mediator.send(GetGroupByIdQuery(group_id=group_id)))


@router.delete(
    "/{group_id}/tasks/{task_id}",
    response_model=GroupResponse,
    responses=NOT_FOUND,
    summary="Remove a task from a group",
)
async def remove_task_from_group(group_id: UUID, task_id: UUID, mediator: FromDishka[Mediator]) -> GroupResponse:
    await mediator.send(RemoveTaskFromGroupCommand(group_id=group_id, task_id=task_id))
    return GroupResponse.from_dto(await mediator.send(GetGroupByIdQuery(group_id=group_id)))
