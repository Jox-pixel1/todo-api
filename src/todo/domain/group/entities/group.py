from datetime import UTC, datetime
from typing import Self

from todo.domain.common.entities import AggregateRoot
from todo.domain.group.events import GroupCreated, GroupRenamed, TaskAddedToGroup, TaskRemovedFromGroup
from todo.domain.group.exceptions import (
    ForeignTaskError,
    TaskAlreadyInGroupError,
    TaskNotInGroupError,
    TooManyTasksInGroupError,
)
from todo.domain.group.value_objects import GroupID, GroupName, TaskID, UserID

MAX_TASKS_IN_GROUP = 10


class Group(AggregateRoot):
    def __init__(
        self,
        group_id: GroupID,
        user_id: UserID,
        name: GroupName,
        created_at: datetime,
        task_ids: list[TaskID],
    ) -> None:
        self.group_id = group_id
        self.user_id = user_id
        self.name = name
        self.created_at = created_at
        self.task_ids = list(task_ids)

    @classmethod
    def create(cls, user_id: UserID, name: GroupName) -> Self:
        group = cls(
            group_id=GroupID.create(),
            user_id=user_id,
            name=name,
            created_at=datetime.now(UTC),
            task_ids=[],
        )

        group.record_event(
            GroupCreated(
                group_id=group.group_id.value,
                user_id=group.user_id.value,
                name=group.name.value,
                created_at=group.created_at,
            )
        )

        return group

    def rename(self, name: GroupName) -> None:
        self.name = name
        self.record_event(GroupRenamed(group_id=self.group_id.value, name=name.value))

    def add_task(self, task_id: TaskID, task_owner_id: UserID) -> None:
        if task_owner_id != self.user_id:
            raise ForeignTaskError(task_id.value, self.group_id.value)

        if task_id in self.task_ids:
            raise TaskAlreadyInGroupError(task_id.value, self.group_id.value)

        if len(self.task_ids) >= MAX_TASKS_IN_GROUP:
            raise TooManyTasksInGroupError(self.group_id.value, MAX_TASKS_IN_GROUP)

        self.task_ids.append(task_id)
        self.record_event(TaskAddedToGroup(group_id=self.group_id.value, task_id=task_id.value))

    def remove_task(self, task_id: TaskID) -> None:
        if task_id not in self.task_ids:
            raise TaskNotInGroupError(task_id.value, self.group_id.value)

        self.task_ids.remove(task_id)
        self.record_event(TaskRemovedFromGroup(group_id=self.group_id.value, task_id=task_id.value))
