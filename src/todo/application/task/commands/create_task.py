import logging
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator
from todo.application.group.exceptions import GroupNotExistsError
from todo.domain.group import value_objects as group_vo
from todo.domain.group.repositories import GroupRepository
from todo.domain.task.entities import Task
from todo.domain.task.repositories import TaskRepository
from todo.domain.task.value_objects import Deadline, Description, GroupID, Name, Priority, UserID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CreateTaskCommand(Command[UUID]):
    user_id: UUID
    name: str
    description: str
    priority: Priority
    deadline: datetime | None
    group_id: UUID | None


class CreateTaskHandler(CommandHandler[CreateTaskCommand, UUID]):
    def __init__(
        self,
        task_repository: TaskRepository,
        group_repository: GroupRepository,
        uow: UnitOfWork,
        mediator: Mediator,
    ) -> None:
        self._task_repository = task_repository
        self._group_repository = group_repository
        self._uow = uow
        self._mediator = mediator

    async def __call__(self, command: CreateTaskCommand) -> UUID:
        task = Task.create(
            user_id=UserID(command.user_id),
            name=Name(command.name),
            description=Description(command.description),
            priority=command.priority,
            deadline=Deadline(command.deadline) if command.deadline is not None else None,
        )

        events = task.pull_events()

        if command.group_id is not None:
            group = await self._group_repository.acquire_by_id(group_vo.GroupID(command.group_id))

            if group is None:
                raise GroupNotExistsError(command.group_id)

            group.add_task(group_vo.TaskID(task.task_id.value), group_vo.UserID(task.user_id.value))
            task.attach_to_group(GroupID(group.group_id.value))

            await self._task_repository.save(task)
            await self._group_repository.save(group)
            events += task.pull_events() + group.pull_events()
        else:
            await self._task_repository.save(task)

        await self._mediator.publish(events)
        await self._uow.commit()

        logger.info("Task created", extra={"task_id": task.task_id.value, "group_id": command.group_id})

        return task.task_id.value
