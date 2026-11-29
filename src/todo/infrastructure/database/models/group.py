from sqlalchemy import UUID, Column, DateTime, Index, String, Table
from sqlalchemy.orm import composite

from todo.domain.group.entities import Group
from todo.domain.group.value_objects import GroupID, GroupName, UserID
from todo.domain.group.value_objects.name import MAX_GROUP_NAME_LENGTH

from .base import BaseModel, mapper_registry

GROUP_TABLE = Table(
    "groups",
    BaseModel.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("user_id", UUID(as_uuid=True), nullable=False),
    Column("name", String(MAX_GROUP_NAME_LENGTH), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Index("ix_groups_user_id_created_at", "user_id", "created_at"),
)

# Group.task_ids is not mapped: membership is stored in tasks.group_id,
# GroupSQLAlchemyRepository loads it together with the aggregate.
mapper_registry.map_imperatively(
    Group,
    GROUP_TABLE,
    properties={
        "_user_id": GROUP_TABLE.c.user_id,
        "_name": GROUP_TABLE.c.name,
        "group_id": composite(GroupID, GROUP_TABLE.c.id),
        "user_id": composite(UserID, "_user_id"),
        "name": composite(GroupName, "_name"),
        "created_at": GROUP_TABLE.c.created_at,
    },
)
