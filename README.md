# Incident Tracker REST API

REST API сервис учёта инцидентов (`incidents` / `services`) на Python (FastAPI) с поддержкой трёх хранилищ (`memdb`, `postgres`, `mongo`) и развёртыванием в Docker с Nginx (HTTPS) и Docker Secrets.

---

## Практическая работа №3: Запуск в Docker (Nginx + FastAPI + PostgreSQL)

### 1. Подготовка секретов и SSL-сертификатов
Секреты и приватные ключи не хранятся в репозитории и монтируются внутрь контейнеров через `docker secrets`:

```bash
mkdir -p secrets
echo "StrongDbPass123!" > secrets/db_password.txt
echo "StrongGitlabPass123!" > secrets/gitlab_root_password.txt

openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout secrets/nginx.key -out secrets/nginx.crt \
  -subj "/CN=localhost"

cp secrets/nginx.crt secrets/gitlab.crt
cp secrets/nginx.key secrets/gitlab.key
```

### 2. Запуск основного стека приложения
Монтирование томов настроено с меткой `:Z`, поэтому отключать SELinux на хост-системе не требуется:

```bash
docker compose up -d --build
```

### 3. Проверка API по HTTPS и наличия записи в PostgreSQL

**Отправка POST-запроса через Nginx по HTTPS (ожидается HTTP 200):**
```bash
curl -k -i -X POST https://localhost/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "id": 10,
    "service_id": 1,
    "service_name": "auth-service",
    "title": "SSL check",
    "description": "Created via Nginx HTTPS",
    "severity": "low",
    "created_at": 1732500000,
    "resolved_at": 0
  }'
```

**Проверка записи напрямую в таблице PostgreSQL:**
```bash
docker exec -it incident-db psql -U postgres -d incidents -c "SELECT * FROM incidents;"
```

### 4. Запуск и проверка GitLab по HTTPS (отдельный compose)

```bash
docker compose -f gitlab/docker-compose.yml up -d
```
После инициализации контейнера (занимает 3–5 минут) проверка главной страницы по HTTPS (ожидается HTTP 200):
```bash
curl -k -I https://localhost:8443/users/sign_in
```

---

## Лабораторная работа №2: Локальный запуск с фейковой БД (`memdb`)

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

После запуска интерактивная документация Swagger UI доступна по адресу `http://localhost:8080/docs`.

### Проверка 4 методов API через `curl`

**GET — получить список инцидентов:**
```bash
curl -i -X GET http://localhost:8080/incidents
```

**POST — создать новый инцидент:**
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

**PUT — обновить инцидент:**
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

**DELETE — удалить инцидент:**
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