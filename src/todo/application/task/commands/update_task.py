import logging
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator
from todo.application.common.pagination import Empty
from todo.application.task.exceptions import TaskNotExistsError
from todo.domain.task.repositories import TaskRepository
from todo.domain.task.value_objects import Deadline, Description, Name, Priority, TaskID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class UpdateTaskCommand(Command[None]):
    task_id: UUID
    name: str | Empty = Empty.UNSET
    description: str | Empty = Empty.UNSET
    priority: Priority | Empty = Empty.UNSET
    deadline: datetime | None | Empty = Empty.UNSET


class UpdateTaskHandler(CommandHandler[UpdateTaskCommand, None]):
    def __init__(self, task_repository: TaskRepository, uow: UnitOfWork, mediator: Mediator) -> None:
        self._task_repository = task_repository
        self._uow = uow
        self._mediator = mediator

    async def __call__(self, command: UpdateTaskCommand) -> None:
        task = await self._task_repository.acquire_by_id(TaskID(command.task_id))

        if task is None:
            raise TaskNotExistsError(command.task_id)

        if not isinstance(command.name, Empty):
            task.set_name(Name(command.name))

        if not isinstance(command.description, Empty):
            task.set_description(Description(command.description))

        if not isinstance(command.priority, Empty):
            task.set_priority(command.priority)

        if not isinstance(command.deadline, Empty):
            task.set_deadline(Deadline(command.deadline) if command.deadline is not None else None)

        await self._task_repository.save(task)
        await self._mediator.publish(task.pull_events())
        await self._uow.commit()

        logger.info("Task updated", extra={"task_id": command.task_id})
