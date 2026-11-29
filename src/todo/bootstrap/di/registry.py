from todo.application.common.mediator import MediatorRegistry
from todo.application.group.commands import (
    AddTaskToGroupCommand,
    AddTaskToGroupHandler,
    CreateGroupCommand,
    CreateGroupHandler,
    DeleteGroupCommand,
    DeleteGroupHandler,
    RemoveTaskFromGroupCommand,
    RemoveTaskFromGroupHandler,
    RenameGroupCommand,
    RenameGroupHandler,
)
from todo.application.group.queries import (
    GetGroupByIdQuery,
    GetGroupByIdQueryHandler,
    GetGroupsQuery,
    GetGroupsQueryHandler,
)
from todo.application.task.commands import (
    CancelTaskCommand,
    CancelTaskHandler,
    CompleteTaskCommand,
    CompleteTaskHandler,
    CreateTaskCommand,
    CreateTaskHandler,
    DeleteTaskCommand,
    DeleteTaskHandler,
    ExpireTaskCommand,
    ExpireTaskHandler,
    UpdateTaskCommand,
    UpdateTaskHandler,
)
from todo.application.task.queries import (
    GetTaskByIdQuery,
    GetTaskByIdQueryHandler,
    GetTasksQuery,
    GetTasksQueryHandler,
)


def build_mediator_registry() -> MediatorRegistry:
    registry = MediatorRegistry()

    # tasks
    registry.register_request(CreateTaskCommand, CreateTaskHandler)
    registry.register_request(UpdateTaskCommand, UpdateTaskHandler)
    registry.register_request(CompleteTaskCommand, CompleteTaskHandler)
    registry.register_request(CancelTaskCommand, CancelTaskHandler)
    registry.register_request(ExpireTaskCommand, ExpireTaskHandler)
    registry.register_request(DeleteTaskCommand, DeleteTaskHandler)
    registry.register_request(GetTaskByIdQuery, GetTaskByIdQueryHandler)
    registry.register_request(GetTasksQuery, GetTasksQueryHandler)

    # groups
    registry.register_request(CreateGroupCommand, CreateGroupHandler)
    registry.register_request(RenameGroupCommand, RenameGroupHandler)
    registry.register_request(DeleteGroupCommand, DeleteGroupHandler)
    registry.register_request(AddTaskToGroupCommand, AddTaskToGroupHandler)
    registry.register_request(RemoveTaskFromGroupCommand, RemoveTaskFromGroupHandler)
    registry.register_request(GetGroupByIdQuery, GetGroupByIdQueryHandler)
    registry.register_request(GetGroupsQuery, GetGroupsQueryHandler)

    # Domain events are recorded by aggregates and published through the mediator.
    # Register handlers here when needed: registry.register_event(TaskCreated, SomeHandler)

    return registry
