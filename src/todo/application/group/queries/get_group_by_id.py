from dataclasses import dataclass
from uuid import UUID

from todo.application.common.queries import Query, QueryHandler
from todo.application.group.dto import GroupDTO
from todo.application.group.exceptions import GroupNotExistsError
from todo.application.group.interfaces.persistence import GroupReader


@dataclass(frozen=True)
class GetGroupByIdQuery(Query[GroupDTO]):
    group_id: UUID


class GetGroupByIdQueryHandler(QueryHandler[GetGroupByIdQuery, GroupDTO]):
    def __init__(self, group_reader: GroupReader) -> None:
        self._group_reader = group_reader

    async def __call__(self, query: GetGroupByIdQuery) -> GroupDTO:
        group = await self._group_reader.get_group_by_id(query.group_id)

        if group is None:
            raise GroupNotExistsError(query.group_id)

        return group
