from typing import Any

from sqlalchemy import ColumnElement, Select

from todo.application.common.pagination import Empty, Pagination, SortOrder


def apply_pagination(
    stmt: Select[Any],
    pagination: Pagination,
    *order_columns: ColumnElement[Any],
) -> Select[Any]:
    if pagination.order is SortOrder.DESC:
        stmt = stmt.order_by(*(column.desc() for column in order_columns))
    else:
        stmt = stmt.order_by(*(column.asc() for column in order_columns))

    if not isinstance(pagination.offset, Empty):
        stmt = stmt.offset(pagination.offset)

    if not isinstance(pagination.limit, Empty):
        stmt = stmt.limit(pagination.limit)

    return stmt
