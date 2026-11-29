import logging
from dataclasses import dataclass
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator
from todo.application.group.exceptions import GroupNotExistsError
from todo.application.task.exceptions import TaskNotExistsError
from todo.domain.group import value_objects as group_vo
from todo.domain.group.repositories import GroupRepository
from todo.domain.task import value_objects as task_vo
from todo.domain.task.repositories import TaskRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AddTaskToGroupCommand(Command[None]):
    group_id: UUID
    task_id: UUID


@dataclass(frozen=True)
class RemoveTaskFromGroupCommand(Command[None]):
    group_id: UUID
    task_id: UUID


class _GroupTaskHandler:
    def __init__(
        self,
        group_repository: GroupRepository,
        task_repository: TaskRepository,
        uow: UnitOfWork,
        mediator: Mediator,
    ) -> None:
        self._group_repository = group_repository
        self._task_repository = task_repository
        self._uow = uow
        self._mediator = mediator


class AddTaskToGroupHandler(_GroupTaskHandler, CommandHandler[AddTaskToGroupCommand, None]):
    async def __call__(self, command: AddTaskToGroupCommand) -> None:
        # Lock order is always group -> task to avoid deadlocks.
        group = await self._group_repository.acquire_by_id(group_vo.GroupID(command.group_id))
        if group is None:
            raise GroupNotExistsError(command.group_id)

        task = await self._task_repository.acquire_by_id(task_vo.TaskID(command.task_id))
        if task is None:
            raise TaskNotExistsError(command.task_id)

        group.add_task(group_vo.TaskID(task.task_id.value), group_vo.UserID(task.user_id.value))
        task.attach_to_group(task_vo.GroupID(group.group_id.value))

        await self._task_repository.save(task)
        await self._group_repository.save(group)
        await self._mediator.publish(group.pull_events() + task.pull_events())
        await self._uow.commit()

        logger.info("Task added to group", extra={"group_id": command.group_id, "task_id": command.task_id})


class RemoveTaskFromGroupHandler(_GroupTaskHandler, CommandHandler[RemoveTaskFromGroupCommand, None]):
    async def __call__(self, command: RemoveTaskFromGroupCommand) -> None:
        group = await self._group_repository.acquire_by_id(group_vo.GroupID(command.group_id))
        if group is None:
            raise GroupNotExistsError(command.group_id)

        task = await self._task_repository.acquire_by_id(task_vo.TaskID(command.task_id))
        if task is None:
            raise TaskNotExistsError(command.task_id)

        group.remove_task(group_vo.TaskID(task.task_id.value))
        task.detach_from_group()

        await self._task_repository.save(task)
        await self._group_repository.save(group)
        await self._mediator.publish(group.pull_events() + task.pull_events())
        await self._uow.commit()

        logger.info("Task removed from group", extra={"group_id": command.group_id, "task_id": command.task_id})
