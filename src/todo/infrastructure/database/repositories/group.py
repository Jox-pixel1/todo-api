from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from todo.application.common.exceptions import RepositoryError
from todo.domain.group.entities import Group
from todo.domain.group.repositories import GroupRepository
from todo.domain.group.value_objects import GroupID, TaskID
from todo.infrastructure.database.models import TASK_TABLE

from .base import SQLAlchemyRepository


class GroupSQLAlchemyRepository(SQLAlchemyRepository, GroupRepository):
    async def acquire_by_id(self, group_id: GroupID) -> Group | None:
        group = await self._session.get(Group, group_id.value, with_for_update=True, populate_existing=True)

        if group is None:
            return None

        # The group row is locked, so membership cannot change under us until commit.
        result = await self._session.execute(
            select(TASK_TABLE.c.id)
            .where(TASK_TABLE.c.group_id == group_id.value)
            .order_by(TASK_TABLE.c.created_at, TASK_TABLE.c.id)
        )
        group.task_ids = [TaskID(task_id) for task_id in result.scalars()]

        return group

    async def save(self, group: Group) -> None:
        self._session.add(group)
        try:
            await self._session.flush()
        except IntegrityError as err:
            raise RepositoryError from err

    async def delete(self, group: Group) -> None:
        await self._session.delete(group)
        await self._session.flush()
