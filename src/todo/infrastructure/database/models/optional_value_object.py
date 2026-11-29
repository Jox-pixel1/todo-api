from collections.abc import Callable
from typing import Any

from sqlalchemy.orm import synonym


def optional_value_object(column_attr: str, factory: Callable[[Any], Any]) -> Any:
    """Maps a nullable column to `ValueObject | None`.

    `composite()` always builds the value object, even when the column is NULL,
    so nullable single-value objects are mapped through a synonym with a converting descriptor.
    """

    def getter(obj: Any) -> Any:
        raw = getattr(obj, column_attr)
        return None if raw is None else factory(raw)

    def setter(obj: Any, value: Any) -> None:
        setattr(obj, column_attr, None if value is None else value.value)

    return synonym(column_attr, descriptor=property(getter, setter))
