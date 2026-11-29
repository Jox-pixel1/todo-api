import logging
from dataclasses import dataclass
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.task.exceptions import TaskNotExistsError
from todo.domain.task.repositories import TaskRepository
from todo.domain.task.value_objects import TaskID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DeleteTaskCommand(Command[None]):
    task_id: UUID


class DeleteTaskHandler(CommandHandler[DeleteTaskCommand, None]):
    def __init__(self, task_repository: TaskRepository, uow: UnitOfWork) -> None:
        self._task_repository = task_repository
        self._uow = uow

    async def __call__(self, command: DeleteTaskCommand) -> None:
        task = await self._task_repository.acquire_by_id(TaskID(command.task_id))

        if task is None:
            raise TaskNotExistsError(command.task_id)

        await self._task_repository.delete(task)
        await self._uow.commit()

        logger.info("Task deleted", extra={"task_id": command.task_id})
