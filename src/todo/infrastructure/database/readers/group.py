from collections import defaultdict
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, func, select

from todo.application.common.pagination import Empty, PaginatedItemsDTO, Pagination, PaginationResult
from todo.application.group.dto import GroupDTO, GroupsDTO
from todo.application.group.interfaces.persistence import GroupFilters, GroupReader
from todo.infrastructure.database.converters import convert_db_row_to_group_dto
from todo.infrastructure.database.models import GROUP_TABLE, TASK_TABLE

from .base import SQLAlchemyReader
from .pagination import apply_pagination


class GroupSQLAlchemyReader(SQLAlchemyReader, GroupReader):
    async def get_group_by_id(self, group_id: UUID) -> GroupDTO | None:
        result = await self._session.execute(select(GROUP_TABLE).where(GROUP_TABLE.c.id == group_id))
        row = result.one_or_none()

        if row is None:
            return None

        task_ids = await self._get_task_ids([group_id])
        return convert_db_row_to_group_dto(row, task_ids.get(group_id, []))

    async def get_groups(self, filters: GroupFilters, pagination: Pagination) -> GroupsDTO:
        conditions: list[ColumnElement[Any]] = []

        if not isinstance(filters.user_id, Empty):
            conditions.append(GROUP_TABLE.c.user_id == filters.user_id)

        total = await self._session.scalar(select(func.count()).select_from(GROUP_TABLE).where(*conditions)) or 0

        stmt = apply_pagination(
            select(GROUP_TABLE).where(*conditions),
            pagination,
            GROUP_TABLE.c.created_at,
            GROUP_TABLE.c.id,
        )
        rows = (await self._session.execute(stmt)).all()
        task_ids = await self._get_task_ids([row.id for row in rows])

        return PaginatedItemsDTO(
            data=[convert_db_row_to_group_dto(row, task_ids.get(row.id, [])) for row in rows],
            pagination=PaginationResult.from_pagination(pagination, total),
        )

    async def _get_task_ids(self, group_ids: list[UUID]) -> dict[UUID, list[UUID]]:
        if not group_ids:
            return {}

        result = await self._session.execute(
            select(TASK_TABLE.c.group_id, TASK_TABLE.c.id)
            .where(TASK_TABLE.c.group_id.in_(group_ids))
            .order_by(TASK_TABLE.c.created_at, TASK_TABLE.c.id)
        )

        task_ids: dict[UUID, list[UUID]] = defaultdict(list)
        for group_id, task_id in result:
            task_ids[group_id].append(task_id)

        return task_ids
