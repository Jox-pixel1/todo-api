from sqlalchemy.exc import IntegrityError

from todo.application.common.exceptions import RepositoryError
from todo.domain.task.entities import Task
from todo.domain.task.repositories import TaskRepository
from todo.domain.task.value_objects import TaskID

from .base import SQLAlchemyRepository


class TaskSQLAlchemyRepository(SQLAlchemyRepository, TaskRepository):
    async def acquire_by_id(self, task_id: TaskID) -> Task | None:
        return await self._session.get(Task, task_id.value, with_for_update=True)

    async def save(self, task: Task) -> None:
        self._session.add(task)
        try:
            await self._session.flush()
        except IntegrityError as err:
            raise RepositoryError from err

    async def delete(self, task: Task) -> None:
        await self._session.delete(task)
        await self._session.flush()
