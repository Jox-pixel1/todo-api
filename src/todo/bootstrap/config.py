from dataclasses import dataclass, field

from todo.infrastructure.database.config import DBConfig
from todo.presentation.api.config import ApiConfig

from .config_loader import load_config


@dataclass
class AppConfig:
    api: ApiConfig = field(default_factory=ApiConfig)
    db: DBConfig = field(default_factory=DBConfig)


def load_app_config(path: str | None = None) -> AppConfig:
    return load_config(AppConfig, path=path)
