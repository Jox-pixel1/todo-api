from abc import ABC, abstractmethod

from todo.domain.group.entities import Group
from todo.domain.group.value_objects import GroupID


class GroupRepository(ABC):
    @abstractmethod
    async def acquire_by_id(self, group_id: GroupID) -> Group | None:
        raise NotImplementedError

    @abstractmethod
    async def save(self, group: Group) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, group: Group) -> None:
        raise NotImplementedError
