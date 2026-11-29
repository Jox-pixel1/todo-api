from dataclasses import dataclass

from todo.application.common.pagination import Pagination
from todo.application.common.queries import Query, QueryHandler
from todo.application.task.dto import TasksDTO
from todo.application.task.interfaces.persistence import TaskFilters, TaskReader


@dataclass(frozen=True)
class GetTasksQuery(Query[TasksDTO]):
    filters: TaskFilters
    pagination: Pagination


class GetTasksQueryHandler(QueryHandler[GetTasksQuery, TasksDTO]):
    def __init__(self, task_reader: TaskReader) -> None:
        self._task_reader = task_reader

    async def __call__(self, query: GetTasksQuery) -> TasksDTO:
        return await self._task_reader.get_tasks(query.filters, query.pagination)
