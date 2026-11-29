from dataclasses import asdict
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from todo.application.group.dto import GroupDTO, GroupsDTO
from todo.domain.group.value_objects.name import MAX_GROUP_NAME_LENGTH

from .common import PaginationResponse


class CreateGroupRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"example": {"user_id": "0196c1a2-0000-7000-8000-000000000001", "name": "Shopping"}}
    )

    user_id: UUID
    name: str = Field(min_length=1, max_length=MAX_GROUP_NAME_LENGTH)


class RenameGroupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=MAX_GROUP_NAME_LENGTH)


class GroupResponse(BaseModel):
    group_id: UUID
    user_id: UUID
    name: str
    created_at: datetime
    task_ids: list[UUID]

    @classmethod
    def from_dto(cls, dto: GroupDTO) -> GroupResponse:
        return cls.model_validate(asdict(dto))


class GroupsResponse(BaseModel):
    data: list[GroupResponse]
    pagination: PaginationResponse

    @classmethod
    def from_dto(cls, dto: GroupsDTO) -> GroupsResponse:
        return cls(
            data=[GroupResponse.from_dto(group) for group in dto.data],
            pagination=PaginationResponse.from_result(dto.pagination),
        )
