from sqlalchemy import UUID, Column, DateTime, Enum, ForeignKey, Index, String, Table
from sqlalchemy.orm import composite

from todo.domain.task.entities import Task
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
from todo.domain.task.value_objects.description import MAX_DESCRIPTION_LENGTH
from todo.domain.task.value_objects.name import MAX_TASK_NAME_LENGTH

from .base import BaseModel, mapper_registry
from .optional_value_object import optional_value_object

TASK_TABLE = Table(
    "tasks",
    BaseModel.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("user_id", UUID(as_uuid=True), nullable=False),
    Column("group_id", UUID(as_uuid=True), ForeignKey("groups.id", ondelete="SET NULL"), nullable=True),
    Column("name", String(MAX_TASK_NAME_LENGTH), nullable=False),
    Column("description", String(MAX_DESCRIPTION_LENGTH), nullable=False),
    Column("status", Enum(TaskStatus, name="task_status"), nullable=False),
    Column("priority", Enum(Priority, name="task_priority"), nullable=False),
    Column("deadline", DateTime(timezone=True), nullable=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("completed_at", DateTime(timezone=True), nullable=True),
    Index("ix_tasks_user_id_created_at", "user_id", "created_at"),
    Index("ix_tasks_group_id", "group_id"),
)

mapper_registry.map_imperatively(
    Task,
    TASK_TABLE,
    properties={
        "_user_id": TASK_TABLE.c.user_id,
        "_group_id": TASK_TABLE.c.group_id,
        "_name": TASK_TABLE.c.name,
        "_description": TASK_TABLE.c.description,
        "_deadline": TASK_TABLE.c.deadline,
        "task_id": composite(TaskID, TASK_TABLE.c.id),
        "user_id": composite(UserID, "_user_id"),
        "group_id": optional_value_object("_group_id", GroupID),
        "name": composite(Name, "_name"),
        "description": composite(Description, "_description"),
        "deadline": optional_value_object("_deadline", Deadline),
        "status": TASK_TABLE.c.status,
        "priority": TASK_TABLE.c.priority,
        "created_at": TASK_TABLE.c.created_at,
        "completed_at": TASK_TABLE.c.completed_at,
    },
)
