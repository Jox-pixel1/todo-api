from collections.abc import AsyncIterator

from dishka import AsyncContainer, Provider, Scope, from_context, provide
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from todo.application.common.interfaces import UnitOfWork
from todo.application.common.mediator import Mediator, MediatorRegistry
from todo.application.group.commands import (
    AddTaskToGroupHandler,
    CreateGroupHandler,
    DeleteGroupHandler,
    RemoveTaskFromGroupHandler,
    RenameGroupHandler,
)
from todo.application.group.interfaces.persistence import GroupReader
from todo.application.group.queries import GetGroupByIdQueryHandler, GetGroupsQueryHandler
from todo.application.task.commands import (
    CancelTaskHandler,
    CompleteTaskHandler,
    CreateTaskHandler,
    DeleteTaskHandler,
    ExpireTaskHandler,
    UpdateTaskHandler,
)
from todo.application.task.interfaces.persistence import TaskReader
from todo.application.task.queries import GetTaskByIdQueryHandler, GetTasksQueryHandler
from todo.bootstrap.config import AppConfig
from todo.domain.group.repositories import GroupRepository
from todo.domain.task.repositories import TaskRepository
from todo.infrastructure.database import models  # noqa: F401  (registers imperative mappings)
from todo.infrastructure.database.config import DBConfig
from todo.infrastructure.database.main import build_sa_engine, build_sa_session_factory
from todo.infrastructure.database.readers import GroupSQLAlchemyReader, TaskSQLAlchemyReader
from todo.infrastructure.database.repositories import GroupSQLAlchemyRepository, TaskSQLAlchemyRepository
from todo.infrastructure.database.uow import SQLAlchemyUoW

from .mediator import DishkaMediator
from .registry import build_mediator_registry


class ConfigProvider(Provider):
    scope = Scope.APP
    config = from_context(AppConfig, scope=Scope.APP)

    @provide
    def db_config(self, config: AppConfig) -> DBConfig:
        return config.db


class InfrastructureProvider(Provider):
    scope = Scope.APP

    @provide
    async def engine(self, db_config: DBConfig) -> AsyncIterator[AsyncEngine]:
        async with build_sa_engine(db_config) as engine:
            yield engine

    @provide
    def session_factory(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return build_sa_session_factory(engine)

    @provide
    def mediator_registry(self) -> MediatorRegistry:
        return build_mediator_registry()


class RequestProvider(Provider):
    scope = Scope.REQUEST

    @provide
    async def session(self, session_factory: async_sessionmaker[AsyncSession]) -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    uow = provide(SQLAlchemyUoW, provides=UnitOfWork)

    task_repository = provide(TaskSQLAlchemyRepository, provides=TaskRepository)
    group_repository = provide(GroupSQLAlchemyRepository, provides=GroupRepository)
    task_reader = provide(TaskSQLAlchemyReader, provides=TaskReader)
    group_reader = provide(GroupSQLAlchemyReader, provides=GroupReader)

    @provide
    def mediator(self, registry: MediatorRegistry, container: AsyncContainer) -> Mediator:
        return DishkaMediator(registry, container)

    # task handlers
    create_task_handler = provide(CreateTaskHandler)
    update_task_handler = provide(UpdateTaskHandler)
    complete_task_handler = provide(CompleteTaskHandler)
    cancel_task_handler = provide(CancelTaskHandler)
    expire_task_handler = provide(ExpireTaskHandler)
    delete_task_handler = provide(DeleteTaskHandler)
    get_task_by_id_handler = provide(GetTaskByIdQueryHandler)
    get_tasks_handler = provide(GetTasksQueryHandler)

    # group handlers
    create_group_handler = provide(CreateGroupHandler)
    rename_group_handler = provide(RenameGroupHandler)
    delete_group_handler = provide(DeleteGroupHandler)
    add_task_to_group_handler = provide(AddTaskToGroupHandler)
    remove_task_from_group_handler = provide(RemoveTaskFromGroupHandler)
    get_group_by_id_handler = provide(GetGroupByIdQueryHandler)
    get_groups_handler = provide(GetGroupsQueryHandler)


def get_providers() -> tuple[Provider, ...]:
    return ConfigProvider(), InfrastructureProvider(), RequestProvider()
