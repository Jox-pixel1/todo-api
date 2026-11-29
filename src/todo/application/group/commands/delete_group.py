import logging
from dataclasses import dataclass
from uuid import UUID

from todo.application.common.commands import Command, CommandHandler
from todo.application.common.interfaces import UnitOfWork
from todo.application.group.exceptions import GroupNotExistsError
from todo.domain.group.repositories import GroupRepository
from todo.domain.group.value_objects import GroupID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DeleteGroupCommand(Command[None]):
    group_id: UUID


class DeleteGroupHandler(CommandHandler[DeleteGroupCommand, None]):
    """Deletes the group only; its tasks stay and are detached (tasks.group_id -> NULL)."""

    def __init__(self, group_repository: GroupRepository, uow: UnitOfWork) -> None:
        self._group_repository = group_repository
        self._uow = uow

    async def __call__(self, command: DeleteGroupCommand) -> None:
        group = await self._group_repository.acquire_by_id(GroupID(command.group_id))

        if group is None:
            raise GroupNotExistsError(command.group_id)

        await self._group_repository.delete(group)
        await self._uow.commit()

        logger.info("Group deleted", extra={"group_id": command.group_id})
