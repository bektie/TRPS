# GateLog — контроль доступа и посещаемости
Учебная система проходной: пропуска, вход/выход, журнал разрешённых и отклонённых попыток, отчёт по посещаемости. Физический считыватель заменён программным имитатором. Модули M01, M03–M13, M15; M02, M14, M16, M17 исключены.

## Запуск локального демонстрационного режима
Python 3.11+; `python -m venv .venv`; активируйте окружение; `pip install -e '.[dev]'`.
`cp .env.example .env`; задайте `JWT_SECRET` случайной строкой не короче 32 символов и `ADMIN_PASSWORD`, `OPERATOR_PASSWORD`, `REPORTER_PASSWORD` собственными паролями (не менее 8 символов каждый). `uvicorn gatelog.app:create_app --factory --port 8080`.
В режиме `STORAGE=memory` данные теряются при перезапуске. Для PostgreSQL используйте Compose и миграции (см. ниже). Начальная учётная запись `admin`, пароль из окружения. В интерфейсе создайте пропуск, зарегистрируйте вход и выход, откройте отчёт.

## PostgreSQL и инфраструктура
`docker compose up --build` (после заполнения .env; установите STORAGE=postgres). Вход через http://localhost:5173 или Swagger http://localhost:8080/docs. Миграции: `docker compose run --rm api alembic upgrade head` (до запуска API при первом развёртывании; в Compose также выполняются при старте). Frontend локально: `cd frontend && npm install && npm run schemas && npm run dev`.

## Проверки
`pytest -q` — модульные и HTTP тесты в памяти. `coverage run --branch -m pytest && coverage report`. Интеграционные тесты: `TEST_DATABASE_URL=postgresql://... pytest -m integration` после миграций. Для контейнерных проверок нужны Docker и сеть. Результаты, реально полученные в среде подготовки, см. `docs/verification.md`.

## Документы
- [Требования](docs/requirements.md), [карта историй](docs/user-story-map.md), [процесс](docs/process.md).
- [Архитектура](docs/architecture/overview.md), [ADR](docs/adr/README.md), [API](docs/api/openapi.yaml).
- [Отчёт о качестве](docs/quality/strategy.md), [состояние выполнения](docs/module-status.md).

Учебный прототип; не предназначен для управления реальной проходной. Состав команды, согласование с преподавателем, внешнее ревью, измерения на стенде и факты публикации не вымышлены.
# TRPS
