# Використовуємо офіційний Python образ
FROM python:3.10-slim

# Встановлення системних залежностей
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Створення робочої директорії
WORKDIR /app

# Копіювання файлу залежностей
COPY requirements.txt .

# Встановлення Python залежностей
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копіювання коду додатка
COPY app/ ./app/
COPY frontend/ ./frontend/
COPY models/ ./models/

# Створення директорій для даних (якщо потрібно)
RUN mkdir -p data/physical_receipts data/screenshot_receipts

# Відкриття порту
EXPOSE 8000

# Налаштування змінних середовища
ENV PYTHONPATH="/app"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Команда запуску
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Опціональні лейбли для метаданих
LABEL maintainer="Receipt Screen Detector"
LABEL description="Веб-сервіс для детекції знімків екрана чеків"
LABEL version="1.0.0"
