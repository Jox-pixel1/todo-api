from typing import Protocol

from todo.application.common.commands import Command
from todo.application.common.queries import Query
from todo.domain.common.events import Event


class Mediator(Protocol):
    async def send[R](self, request: Command[R] | Query[R]) -> R:
        raise NotImplementedError

    async def publish(self, events: Event | list[Event]) -> None:
        raise NotImplementedError
