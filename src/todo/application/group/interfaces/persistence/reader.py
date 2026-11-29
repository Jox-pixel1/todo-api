from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from todo.application.common.pagination import Empty, Pagination
from todo.application.group.dto import GroupDTO, GroupsDTO


@dataclass(frozen=True)
class GroupFilters:
    user_id: UUID | Empty = Empty.UNSET


class GroupReader(Protocol):
    async def get_group_by_id(self, group_id: UUID) -> GroupDTO | None:
        raise NotImplementedError

    async def get_groups(self, filters: GroupFilters, pagination: Pagination) -> GroupsDTO:
        raise NotImplementedError
