#!/bin/bash

# Скрипт швидкого запуску Receipt Screen Detector

echo "🧾 Receipt Screen Detector - Швидкий запуск"
echo "==========================================="

# Перевірка наявності Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не знайдений. Встановіть Python 3.9+ та спробуйте знову."
    exit 1
fi

echo "✅ Python знайдений: $(python3 --version)"

# Створення віртуального середовища якщо його немає
if [ ! -d "venv" ]; then
    echo "📦 Створення віртуального середовища..."
    python3 -m venv venv
fi

# Активація віртуального середовища
echo "🔧 Активація віртуального середовища..."
source venv/bin/activate

# Встановлення залежностей
echo "📚 Встановлення залежностей..."
pip install --upgrade pip
pip install -r requirements.txt

# Створення папок для даних якщо їх немає
mkdir -p data/physical_receipts
mkdir -p data/screenshot_receipts
mkdir -p models

# Перевірка наявності моделі
if [ ! -f "models/best_model.pth" ]; then
    echo "⚠️  Навчена модель не знайдена!"
    echo "   Сервіс буде використовувати модель з випадковими вагами для демонстрації."
    echo "   Для тренування власної моделі:"
    echo "   1. Додайте дані в папки data/physical_receipts та data/screenshot_receipts"
    echo "   2. Запустіть: python train.py"
fi

echo ""
echo "🚀 Запуск сервера..."
echo "   URL: http://127.0.0.1:8000"
echo "   API документація: http://127.0.0.1:8000/docs"
echo "   Натисніть Ctrl+C для зупинки"
echo ""

# Запуск сервера
python run.py --host 127.0.0.1 --port 8000 --reload
