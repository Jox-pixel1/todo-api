from dataclasses import dataclass

from todo.application.common.pagination import Pagination
from todo.application.common.queries import Query, QueryHandler
from todo.application.group.dto import GroupsDTO
from todo.application.group.interfaces.persistence import GroupFilters, GroupReader


@dataclass(frozen=True)
class GetGroupsQuery(Query[GroupsDTO]):
    filters: GroupFilters
    pagination: Pagination


class GetGroupsQueryHandler(QueryHandler[GetGroupsQuery, GroupsDTO]):
    def __init__(self, group_reader: GroupReader) -> None:
        self._group_reader = group_reader

    async def __call__(self, query: GetGroupsQuery) -> GroupsDTO:
        return await self._group_reader.get_groups(query.filters, query.pagination)
