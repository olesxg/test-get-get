# Makefile для Receipt Screen Detector проєкту
.PHONY: help install dev run train docker-build docker-run test clean

# Показ доступних команд
help:
	@echo "🧾 Receipt Screen Detector - Доступні команди:"
	@echo ""
	@echo "📦 Установка:"
	@echo "  install     - Установка залежностей"
	@echo "  dev         - Установка залежностей для розробки"
	@echo ""
	@echo "🚀 Запуск:"
	@echo "  run         - Запуск локального сервера"
	@echo "  run-prod    - Запуск production сервера"
	@echo ""
	@echo "🎯 Тренування:"
	@echo "  train       - Тренування моделі з дефолтними параметрами"
	@echo "  train-demo  - Тренування на демо-даних"
	@echo ""
	@echo "🐳 Docker:"
	@echo "  docker-build - Збірка Docker образу"
	@echo "  docker-run   - Запуск у Docker контейнері"
	@echo "  docker-compose - Запуск з docker-compose"
	@echo ""
	@echo "🧪 Тестування:"
	@echo "  test        - Запуск тестів API"
	@echo "  example     - Запуск прикладів використання"
	@echo ""
	@echo "🧹 Очищення:"
	@echo "  clean       - Видалення тимчасових файлів"
	@echo "  clean-all   - Повне очищення (включно з моделлю)"

# Установка залежностей
install:
	pip install -r requirements.txt

# Установка для розробки
dev:
	pip install -r requirements.txt
	pip install black flake8 pytest

# Запуск локального сервера
run:
	uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Запуск production сервера
run-prod:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# Тренування моделі
train:
	python train.py

# Тренування на демо-даних
train-demo:
	python train.py --epochs 5

# Docker збірка
docker-build:
	docker build -t receipt-screen-detector .

# Docker запуск
docker-run:
	docker run -p 8000:8000 receipt-screen-detector

# Docker Compose
docker-compose:
	docker-compose up --build

# Тестування API
test:
	python test_api.py

# Приклади використання
example:
	python example.py

# Очищення тимчасових файлів
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	find . -name "*.pyo" -delete 2>/dev/null || true
	find . -name "*.log" -delete 2>/dev/null || true

# Повне очищення
clean-all: clean
	rm -rf models/best_model.pth
	rm -rf data/
	rm -rf samples/
