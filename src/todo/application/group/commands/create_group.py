import logging
from dataclasses import dataclass
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator
from todo.domain.group.entities import Group
from todo.domain.group.repositories import GroupRepository
from todo.domain.group.value_objects import GroupName, UserID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CreateGroupCommand(Command[UUID]):
    user_id: UUID
    name: str


class CreateGroupHandler(CommandHandler[CreateGroupCommand, UUID]):
    def __init__(self, group_repository: GroupRepository, uow: UnitOfWork, mediator: Mediator) -> None:
        self._group_repository = group_repository
        self._uow = uow
        self._mediator = mediator

    async def __call__(self, command: CreateGroupCommand) -> UUID:
        group = Group.create(user_id=UserID(command.user_id), name=GroupName(command.name))

        await self._group_repository.save(group)
        await self._mediator.publish(group.pull_events())
        await self._uow.commit()

        logger.info("Group created", extra={"group_id": group.group_id.value})

        return group.group_id.value
