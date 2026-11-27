# Используем официальный облегчённый образ Python 3.11 на базе Debian
FROM python:3.11-slim

# Отключаем создание .pyc-файлов для экономии места в контейнере
ENV PYTHONDONTWRITEBYTECODE=1

# Отключаем буферизацию вывода, чтобы логи Uvicorn сразу попадали в docker logs
ENV PYTHONUNBUFFERED=1

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл зависимостей отдельно от кода для кэширования слоёв Docker
COPY requirements.txt .

# Устанавливаем Python-библиотеки без сохранения кэша pip
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код приложения внутрь контейнера
COPY ./app ./app

# Указываем порт, который слушает приложение внутри контейнера
EXPOSE 8080

# Запускаем ASGI-сервер Uvicorn на всех сетевых интерфейсах
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]