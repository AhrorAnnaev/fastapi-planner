# Planner — учебный проект FastAPI

Продолжение практических работ Аннаева №1–6. В этой версии сохранён домен планировщика мероприятий (events) и добавлены MongoDB/Beanie, JSON API, браузерная страница, тесты и Docker Compose.

## Быстрый старт (без MongoDB)

```bash
python -m venv .venv
# Windows Git Bash: source .venv/Scripts/activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# режим memory:// используется только для демонстрации и тестов
uvicorn app.main:app --reload --port 8080
```

Откройте http://127.0.0.1:8080, документация API: http://127.0.0.1:8080/docs.

## Вариант SQLite из ПЗ №7

Установив зависимости, задайте `DATABASE_URL=sqlite:///./planner.db` и запустите Uvicorn. Адаптер `app/database/sql_store.py` использует SQLModel и SQLite; схема `app/models/sql_event.py` сохранена как этап ПЗ №7.

## Запуск с MongoDB

```bash
cp .env.example .env
# В .env задайте DATABASE_URL=mongodb://localhost:27017/planner
uvicorn app.main:app --reload --port 8080
```

Или запустить весь стек: `docker compose up --build`. UI — `/`, API CRUD — `/api/events`, health — `/health`.

## Проверка

```bash
pytest -q
```
В тестах используется изолированный режим `memory://`, поэтому тесты не меняют пользовательскую базу MongoDB. Проверка соединения с MongoDB выполняется только при заданном `DATABASE_URL`.

## Текущие ограничения

Проект учебный: в API реализован CRUD мероприятий; маршруты аутентификации и пользовательского сервиса из ранних работ пока не добавлены в финальную ветку. `SECRET_KEY` задан только как пример и должен быть заменён перед реальным развёртыванием. Для GitHub не добавляйте `.env`, токены и реальные секреты.
