from dataclasses import dataclass
from uuid import UUID

from todo.application.common.queries import Query, QueryHandler
from todo.application.task.dto import TaskDTO
from todo.application.task.exceptions import TaskNotExistsError
from todo.application.task.interfaces.persistence import TaskReader


@dataclass(frozen=True)
class GetTaskByIdQuery(Query[TaskDTO]):
    task_id: UUID


class GetTaskByIdQueryHandler(QueryHandler[GetTaskByIdQuery, TaskDTO]):
    def __init__(self, task_reader: TaskReader) -> None:
        self._task_reader = task_reader

    async def __call__(self, query: GetTaskByIdQuery) -> TaskDTO:
        task = await self._task_reader.get_task_by_id(query.task_id)

        if task is None:
            raise TaskNotExistsError(query.task_id)

        return task
