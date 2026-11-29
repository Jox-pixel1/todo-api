from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, func, select

from todo.application.common.pagination import Empty, PaginatedItemsDTO, Pagination, PaginationResult
from todo.application.task.dto import TaskDTO, TasksDTO
from todo.application.task.interfaces.persistence import TaskFilters, TaskReader
from todo.infrastructure.database.converters import convert_db_row_to_task_dto
from todo.infrastructure.database.models import TASK_TABLE

from .base import SQLAlchemyReader
from .pagination import apply_pagination


class TaskSQLAlchemyReader(SQLAlchemyReader, TaskReader):
    async def get_task_by_id(self, task_id: UUID) -> TaskDTO | None:
        result = await self._session.execute(select(TASK_TABLE).where(TASK_TABLE.c.id == task_id))
        row = result.one_or_none()
        return None if row is None else convert_db_row_to_task_dto(row)

    async def get_tasks(self, filters: TaskFilters, pagination: Pagination) -> TasksDTO:
        conditions = self._build_conditions(filters)

        total = await self._session.scalar(select(func.count()).select_from(TASK_TABLE).where(*conditions)) or 0

        stmt = apply_pagination(
            select(TASK_TABLE).where(*conditions),
            pagination,
            TASK_TABLE.c.created_at,
            TASK_TABLE.c.id,
        )
        result = await self._session.execute(stmt)

        return PaginatedItemsDTO(
            data=[convert_db_row_to_task_dto(row) for row in result],
            pagination=PaginationResult.from_pagination(pagination, total),
        )

    @staticmethod
    def _build_conditions(filters: TaskFilters) -> list[ColumnElement[Any]]:
        conditions: list[ColumnElement[Any]] = []

        if not isinstance(filters.user_id, Empty):
            conditions.append(TASK_TABLE.c.user_id == filters.user_id)

        if not isinstance(filters.group_id, Empty):
            conditions.append(TASK_TABLE.c.group_id == filters.group_id)

        if not isinstance(filters.status, Empty):
            conditions.append(TASK_TABLE.c.status == filters.status)

        if not isinstance(filters.priority, Empty):
            conditions.append(TASK_TABLE.c.priority == filters.priority)

        return conditions
