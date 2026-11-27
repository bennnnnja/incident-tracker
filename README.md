# Incident Tracker REST API

Python (FastAPI) с моделью данных учёта инцидентов (`incidents` / `services`) и поддержкой трёх хранилищ: `memdb` (по умолчанию), `postgres`, `mongo`.

## Требования
- Python 3.10+

## Сборка и запуск (фейковая БД `memdb` для проверки)

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

После запуска Swagger UI доступен по адресу `http://localhost:8080/docs`.

## Проверка 4 методов API через `curl`

**1. GET — получить список инцидентов:**
```bash
curl -i -X GET http://localhost:8080/incidents
```

**2. POST — создать новый инцидент (ожидается HTTP 200):**
```bash
curl -i -X POST http://localhost:8080/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "id": 3,
    "service_id": 1,
    "service_name": "auth-service",
    "title": "Memory leak",
    "description": "RSS grows 100MB/hour",
    "severity": "medium",
    "created_at": 1732410000,
    "resolved_at": 0
  }'
```

**3. PUT — обновить инцидент:**
```bash
curl -i -X PUT http://localhost:8080/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "id": 3,
    "service_id": 1,
    "service_name": "auth-service",
    "title": "Memory leak (fixed)",
    "description": "Patched in v1.2.4",
    "severity": "low",
    "created_at": 1732410000,
    "resolved_at": 1732415000
  }'
```

**4. DELETE — удалить инцидент:**
```bash
curl -i -X DELETE http://localhost:8080/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "id": 3,
    "service_id": 1,
    "title": "",
    "description": ""
  }'
```

## Настройка для PostgreSQL и MongoDB (переменные окружения и Docker Secrets)

Выбор хранилища задаётся переменной `DB_TYPE` (`memdb` | `postgres` | `mongo`):

* **PostgreSQL (`DB_TYPE=postgres`):**
  * `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`
  * `POSTGRES_PASSWORD` или `POSTGRES_PASSWORD_FILE` (путь к файлу секрета, например `/run/secrets/db_password`)
  * Схема таблиц находится в `schema.sql`

* **MongoDB (`DB_TYPE=mongo`):**
  * `MONGO_HOST`, `MONGO_PORT`, `MONGO_DB`, `MONGO_USER`
  * `MONGO_PASSWORD` или `MONGO_PASSWORD_FILE`