import logging
from dataclasses import dataclass
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator
from todo.application.group.exceptions import GroupNotExistsError
from todo.domain.group.repositories import GroupRepository
from todo.domain.group.value_objects import GroupID, GroupName

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RenameGroupCommand(Command[None]):
    group_id: UUID
    name: str


class RenameGroupHandler(CommandHandler[RenameGroupCommand, None]):
    def __init__(self, group_repository: GroupRepository, uow: UnitOfWork, mediator: Mediator) -> None:
        self._group_repository = group_repository
        self._uow = uow
        self._mediator = mediator

    async def __call__(self, command: RenameGroupCommand) -> None:
        group = await self._group_repository.acquire_by_id(GroupID(command.group_id))

        if group is None:
            raise GroupNotExistsError(command.group_id)

        group.rename(GroupName(command.name))

        await self._group_repository.save(group)
        await self._mediator.publish(group.pull_events())
        await self._uow.commit()

        logger.info("Group renamed", extra={"group_id": command.group_id})
