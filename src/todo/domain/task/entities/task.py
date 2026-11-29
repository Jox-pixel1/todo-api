from datetime import UTC, datetime
from typing import Self

from todo.domain.common.entities import AggregateRoot
from todo.domain.task.events import (
    TaskCreated,
    TaskDeadlineUpdated,
    TaskDescriptionUpdated,
    TaskGroupUpdated,
    TaskNameUpdated,
    TaskPriorityUpdated,
    TaskStatusUpdated,
)
from todo.domain.task.exceptions import TaskAlreadyInGroupError
from todo.domain.task.value_objects import (
    Deadline,
    Description,
    GroupID,
    Name,
    Priority,
    TaskID,
    TaskStatus,
    UserID,
)


class Task(AggregateRoot):
    def __init__(
        self,
        task_id: TaskID,
        user_id: UserID,
        group_id: GroupID | None,
        name: Name,
        description: Description,
        status: TaskStatus,
        priority: Priority,
        deadline: Deadline | None,
        created_at: datetime,
        completed_at: datetime | None,
    ) -> None:
        self.task_id = task_id
        self.user_id = user_id
        self.group_id = group_id
        self.name = name
        self.description = description
        self.status = status
        self.priority = priority
        self.deadline = deadline
        self.created_at = created_at
        self.completed_at = completed_at

    @classmethod
    def create(
        cls,
        user_id: UserID,
        name: Name,
        description: Description,
        priority: Priority,
        deadline: Deadline | None,
    ) -> Self:
        now = datetime.now(UTC)

        if deadline is not None:
            deadline.ensure_in_future(now)

        task = cls(
            task_id=TaskID.create(),
            user_id=user_id,
            group_id=None,
            name=name,
            description=description,
            status=TaskStatus.create(),
            priority=priority,
            deadline=deadline,
            created_at=now,
            completed_at=None,
        )

        task.record_event(
            TaskCreated(
                task_id=task.task_id.value,
                user_id=task.user_id.value,
                name=task.name.value,
                description=task.description.value,
                priority=task.priority.value,
                status=task.status.value,
                deadline=task.deadline.value if task.deadline else None,
                created_at=task.created_at,
            )
        )

        return task

    def set_name(self, name: Name) -> None:
        self.name = name
        self.record_event(TaskNameUpdated(task_id=self.task_id.value, name=name.value))

    def set_description(self, description: Description) -> None:
        self.description = description
        self.record_event(TaskDescriptionUpdated(task_id=self.task_id.value, description=description.value))

    def set_priority(self, priority: Priority) -> None:
        self.priority = priority
        self.record_event(TaskPriorityUpdated(task_id=self.task_id.value, priority=priority.value))

    def set_deadline(self, deadline: Deadline | None) -> None:
        if deadline is not None:
            deadline.ensure_in_future(datetime.now(UTC))

        self.deadline = deadline
        self.record_event(
            TaskDeadlineUpdated(task_id=self.task_id.value, deadline=deadline.value if deadline else None)
        )

    def complete(self) -> None:
        self.status = self.status.complete()
        self.completed_at = datetime.now(UTC)
        self._record_status_updated()

    def expire(self) -> None:
        self.status = self.status.expire()
        self._record_status_updated()

    def cancel(self) -> None:
        self.status = self.status.cancel()
        self._record_status_updated()

    def attach_to_group(self, group_id: GroupID) -> None:
        if self.group_id is not None:
            raise TaskAlreadyInGroupError(self.task_id.value, self.group_id.value)

        self.group_id = group_id
        self.record_event(TaskGroupUpdated(task_id=self.task_id.value, group_id=group_id.value))

    def detach_from_group(self) -> None:
        self.group_id = None
        self.record_event(TaskGroupUpdated(task_id=self.task_id.value, group_id=None))

    def _record_status_updated(self) -> None:
        self.record_event(TaskStatusUpdated(task_id=self.task_id.value, status=self.status.value))
