from typing import Any

from todo.application.task.dto import TaskDTO


def convert_db_row_to_task_dto(row: Any) -> TaskDTO:
    return TaskDTO(
        task_id=row.id,
        user_id=row.user_id,
        group_id=row.group_id,
        name=row.name,
        description=row.description,
        status=row.status.value,
        priority=row.priority.value,
        deadline=row.deadline,
        created_at=row.created_at,
        completed_at=row.completed_at,
    )
