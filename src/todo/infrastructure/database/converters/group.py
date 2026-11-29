from typing import Any
from uuid import UUID

from todo.application.group.dto import GroupDTO


def convert_db_row_to_group_dto(row: Any, task_ids: list[UUID]) -> GroupDTO:
    return GroupDTO(
        group_id=row.id,
        user_id=row.user_id,
        name=row.name,
        created_at=row.created_at,
        task_ids=task_ids,
    )
