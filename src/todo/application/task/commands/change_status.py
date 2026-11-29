import logging
from dataclasses import dataclass
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator
from todo.application.task.exceptions import TaskNotExistsError
from todo.domain.task.entities import Task
from todo.domain.task.repositories import TaskRepository
from todo.domain.task.value_objects import TaskID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CompleteTaskCommand(Command[None]):
    task_id: UUID


@dataclass(frozen=True)
class CancelTaskCommand(Command[None]):
    task_id: UUID


@dataclass(frozen=True)
class ExpireTaskCommand(Command[None]):
    task_id: UUID


class _ChangeTaskStatusHandler:
    def __init__(self, task_repository: TaskRepository, uow: UnitOfWork, mediator: Mediator) -> None:
        self._task_repository = task_repository
        self._uow = uow
        self._mediator = mediator

    async def _change(self, task_id: UUID, action: str) -> None:
        task: Task | None = await self._task_repository.acquire_by_id(TaskID(task_id))

        if task is None:
            raise TaskNotExistsError(task_id)

        getattr(task, action)()

        await self._task_repository.save(task)
        await self._mediator.publish(task.pull_events())
        await self._uow.commit()

        logger.info("Task status changed", extra={"task_id": task_id, "status": task.status.value})


class CompleteTaskHandler(_ChangeTaskStatusHandler, CommandHandler[CompleteTaskCommand, None]):
    async def __call__(self, command: CompleteTaskCommand) -> None:
        await self._change(command.task_id, "complete")


class CancelTaskHandler(_ChangeTaskStatusHandler, CommandHandler[CancelTaskCommand, None]):
    async def __call__(self, command: CancelTaskCommand) -> None:
        await self._change(command.task_id, "cancel")


class ExpireTaskHandler(_ChangeTaskStatusHandler, CommandHandler[ExpireTaskCommand, None]):
    async def __call__(self, command: ExpireTaskCommand) -> None:
        await self._change(command.task_id, "expire")
