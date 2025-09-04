@echo off
REM Скрипт швидкого запуску Receipt Screen Detector для Windows

echo 🧾 Receipt Screen Detector - Швидкий запуск
echo ===========================================

REM Перевірка наявності Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не знайдений. Встановіть Python 3.9+ та спробуйте знову.
    pause
    exit /b 1
)

echo ✅ Python знайдений
python --version

REM Створення віртуального середовища якщо його немає
if not exist "venv" (
    echo 📦 Створення віртуального середовища...
    python -m venv venv
)

REM Активація віртуального середовища
echo 🔧 Активація віртуального середовища...
call venv\Scripts\activate

REM Встановлення залежностей
echo 📚 Встановлення залежностей...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Створення папок для даних якщо їх немає
if not exist "data" mkdir data
if not exist "data\physical_receipts" mkdir data\physical_receipts
if not exist "data\screenshot_receipts" mkdir data\screenshot_receipts
if not exist "models" mkdir models

REM Перевірка наявності моделі
if not exist "models\best_model.pth" (
    echo ⚠️  Навчена модель не знайдена!
    echo    Сервіс буде використовувати модель з випадковими вагами для демонстрації.
    echo    Для тренування власної моделі:
    echo    1. Додайте дані в папки data\physical_receipts та data\screenshot_receipts
    echo    2. Запустіть: python train.py
)

echo.
echo 🚀 Запуск сервера...
echo    URL: http://127.0.0.1:8000
echo    API документація: http://127.0.0.1:8000/docs
echo    Натисніть Ctrl+C для зупинки
echo.

REM Запуск сервера
python run.py --host 127.0.0.1 --port 8000 --reload

pause
