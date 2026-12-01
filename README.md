# Todo Service

Сервис задач с группировкой: задачи со статусами, приоритетами и дедлайнами, группы до 10 задач.
Архитектура по слоям: `domain` → `application` (CQRS + медиатор) → `infrastructure` / `presentation`, сборка зависимостей в `bootstrap` (Dishka).

---

## Запуск

```bash
cp .env.template .env
cp config/config.template.toml config/config.toml
docker compose up --build
```

Поднимаются три контейнера: `postgres`, `migrate` (выполняет `alembic upgrade head` и завершается) и `api`.

| Что | Адрес | Доступ |
|---|---|---|
| **Swagger UI** | [localhost:8000/docs](http://localhost:8000/docs) | без авторизации |
| **PostgreSQL** | `127.0.0.1:5432` | `todo` / `todo`, база `todo` |

### Локально без Docker

```bash
uv sync
# в config/config.toml укажите host = "localhost"
uv run alembic upgrade head
uv run uvicorn --factory todo.bootstrap.entrypoints.api:app_factory --reload
```

---

## API

Все ручки под `/api/v1`.

### Задачи

| Метод | Путь | Что делает |
|---|---|---|
| `POST` | `/tasks` | создать задачу (можно сразу в группу через `group_id`) |
| `GET` | `/tasks` | список: фильтры `user_id`, `group_id`, `status`, `priority`; пагинация `offset`, `limit`, `order` |
| `GET` | `/tasks/{task_id}` | получить задачу |
| `PATCH` | `/tasks/{task_id}` | частичное обновление `name`, `description`, `priority`, `deadline` (`"deadline": null` убирает дедлайн) |
| `POST` | `/tasks/{task_id}/complete` | выполнить |
| `POST` | `/tasks/{task_id}/cancel` | отменить |
| `DELETE` | `/tasks/{task_id}` | удалить |

### Группы

| Метод | Путь | Что делает |
|---|---|---|
| `POST` | `/groups` | создать группу |
| `GET` | `/groups` | список: фильтр `user_id`, пагинация |
| `GET` | `/groups/{group_id}` | группа со списком `task_ids` |
| `PATCH` | `/groups/{group_id}` | переименовать |
| `DELETE` | `/groups/{group_id}` | удалить группу (задачи остаются, `group_id` у них обнуляется) |
| `POST` | `/groups/{group_id}/tasks/{task_id}` | добавить задачу в группу |
| `DELETE` | `/groups/{group_id}/tasks/{task_id}` | убрать задачу из группы |

### Пример

```bash
USER=0196c1a2-0000-7000-8000-000000000001

curl -s -X POST localhost:8000/api/v1/groups \
  -H "Content-Type: application/json" \
  -d "{\"user_id\": \"$USER\", \"name\": \"Покупки\"}"

curl -s -X POST localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d "{\"user_id\": \"$USER\", \"name\": \"Купить молоко\", \"priority\": \"HIGH\",
       \"deadline\": \"2030-01-01T12:00:00Z\", \"group_id\": \"<group_id>\"}"
```

---

## Доменные правила

**Задача**
- имя: 1–30 символов, описание: до 255;
- дедлайн: с таймзоной и только в будущем;
- статусы: `PENDING` → `COMPLETED` / `CANCELED` / `EXPIRED`; переходы только из `PENDING`;
- задача может быть максимум в одной группе.

**Группа**
- имя: 1–50 символов;
- не больше 10 задач;
- в группу можно добавить только задачу того же `user_id`.

Ошибки отдаются в виде `{"code": "<ИмяОшибки>", "detail": "..."}`: 404 (не найдено), 409 (группа переполнена, задача уже в группе), 403 (чужая задача), 422 (нарушение доменных правил).

---

## Как устроено

- **Группа и её задачи.** Принадлежность хранится в `tasks.group_id` (FK с `ON DELETE SET NULL`). Репозиторий группы при загрузке берёт строку группы с `SELECT ... FOR UPDATE` и подтягивает `task_ids`, поэтому лимит в 10 задач держится и при параллельных запросах. Порядок блокировок всегда «группа → задача».
- **Доменные события.** Агрегаты записывают события (`TaskCreated`, `TaskAddedToGroup` и т.д.) и публикуют их через медиатор. Обработчиков пока нет; подключаются одной строкой в `bootstrap/di/registry.py`.
- **Персистентность.** Императивный маппинг SQLAlchemy прямо на доменные сущности, value objects через `composite`. Nullable value objects (`group_id`, `deadline`) маппятся через `synonym`: `composite` для NULL-колонки собрал бы объект с `None` внутри вместо `None`.
- **Чтение.** Запросы идут через ридеры на SQLAlchemy Core и сразу возвращают DTO, минуя агрегаты.

```
src/todo/
├── domain/           # сущности, value objects, события, интерфейсы репозиториев
│   ├── common/
│   ├── task/
│   └── group/
├── application/      # команды, запросы, DTO, интерфейсы ридеров, медиатор
│   ├── common/
│   ├── task/
│   └── group/
├── infrastructure/
│   └── database/     # таблицы + маппинг, репозитории, ридеры, UoW, миграции
├── presentation/
│   └── api/          # FastAPI: роуты, схемы, обработка ошибок
└── bootstrap/        # конфиг, DI-провайдеры, регистрация хендлеров, entrypoint
```

## Технологии

- **[PostgreSQL](https://www.postgresql.org/)** + **[Docker Compose](https://docs.docker.com/compose/)**
- **[FastAPI](https://fastapi.tiangolo.com/)** + **[Pydantic](https://docs.pydantic.dev/)**
- **[SQLAlchemy](https://www.sqlalchemy.org/)** (asyncpg) + **[Alembic](https://alembic.sqlalchemy.org/)**
- **[Dishka](https://dishka.readthedocs.io/)**: внедрение зависимостей
- **[adaptix](https://adaptix.readthedocs.io/)** + **[orjson](https://github.com/ijl/orjson)**: загрузка конфига и сериализация
