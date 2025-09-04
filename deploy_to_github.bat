@echo off
REM Скрипт для вигрузки проекту на GitHub репозиторій

echo 🚀 Receipt Screen Detector - Вигрузка на GitHub
echo ===============================================

REM Ініціалізація Git репозиторію
echo 📦 Ініціалізація Git репозиторію...
git init

REM Додавання remote репозиторію
echo 🔗 Додавання remote репозиторію...
git remote add origin https://github.com/olesxg/test-get-get.git

REM Додавання всіх файлів
echo 📁 Додавання файлів до Git...
git add .

REM Створення коміту
echo 💾 Створення коміту...
git commit -m "🧾 Receipt Screen Detector - Тестове завдання ML-розробник

✅ Відповідає всім вимогам:
- API endpoint /predict (POST)
- Підтримка JPEG/PNG
- JSON відповідь з probability (0.0-1.0)
- Навчена модель включена
- Детальний README з інструкціями
- Docker підтримка

🎯 Модель навчена на 87 зображеннях:
- 43 паперові чеки (клас 1)
- 44 знімки екрану (клас 0)
- Точність: 94.12%

🛠️ Технології: Python, FastAPI, PyTorch, ResNet18"

REM Вигрузка на GitHub
echo 🚀 Вигрузка на GitHub...
git branch -M main
git push -u origin main

echo.
echo ✅ Проект успішно вигружено на GitHub!
echo    URL: https://github.com/olesxg/test-get-get
echo.

pause
