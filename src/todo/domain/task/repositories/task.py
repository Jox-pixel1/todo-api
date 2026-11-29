from abc import ABC, abstractmethod

from todo.domain.task.entities import Task
from todo.domain.task.value_objects import TaskID


class TaskRepository(ABC):
    @abstractmethod
    async def acquire_by_id(self, task_id: TaskID) -> Task | None:
        raise NotImplementedError

    @abstractmethod
    async def save(self, task: Task) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, task: Task) -> None:
        raise NotImplementedError
