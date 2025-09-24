FROM python:3.9-slim

WORKDIR /app

# Установка зависимостей
RUN apt-get update && \
    apt-get install -y gcc libpq-dev && \
    apt-get clean

# Копирование зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование приложения
COPY ./app /app
COPY ./oauth.json /app

# Запуск приложения
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]