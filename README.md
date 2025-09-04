# 🧾 Receipt Screen Detector

**Тестове завдання: ML-розробник**

Веб-сервіс для детекції знімків екрана чеків на основі PyTorch та FastAPI. Модель визначає ймовірність того, що завантажене фото є знімком екрана іншого пристрою, а не оригінальною фотографією паперового чека.

## 📋 Відповідність вимогам

✅ **API Endpoint**: `/predict` (POST)  
✅ **Вхідні дані**: multipart/form-data з ключем `file`  
✅ **Формати**: JPEG, PNG  
✅ **Вихідні дані**: JSON з полем `probability` (0.0-1.0)  
✅ **Технології**: Python, FastAPI, PyTorch  
✅ **Навчена модель**: Включена в репозиторій  
✅ **README**: Детальні інструкції з розгортанням

## 📁 Структура проєкту

```
receipt-screen-detector/
├── app/                    # FastAPI додаток
│   ├── main.py            # Головний файл з API endpoints
│   ├── model.py           # PyTorch модель та предиктор
│   └── utils.py           # Допоміжні функції
├── frontend/              # Frontend інтерфейс
│   └── index.html         # Веб-форма для завантаження фото
├── models/                # Навчені моделі
│   └── best_model.pth     # Краща модель (створюється train.py)
├── data/                  # Дані для тренування (створіть самостійно)
│   ├── physical_receipts/ # Фото паперових чеків (клас 0)
│   └── screenshot_receipts/ # Знімки екрана чеків (клас 1)
├── train.py               # Скрипт тренування моделі
├── requirements.txt       # Python залежності
├── Dockerfile             # Docker конфігурація
└── README.md             # Цей файл
```

## 🚀 Швидкий старт

### Локальна установка

1. **Клонування та навігація:**
```bash
git clone <repository-url>
cd receipt-screen-detector
```

2. **Створення віртуального середовища:**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Установка залежностей:**
```bash
pip install -r requirements.txt
```

4. **Запуск сервера:**
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

5. **Перехід до веб-інтерфейсу:**
Відкрийте браузер і перейдіть на `http://127.0.0.1:8000`

### Docker установка (рекомендовано)

1. **Клонування репозиторію:**
```bash
git clone https://github.com/olesxg/test-get-get.git
cd test-get-get
```

2. **Збірка Docker образу:**
```bash
docker build -t receipt-screen-detector .
```

3. **Запуск контейнера:**
```bash
docker run -p 8000:8000 receipt-screen-detector
```

4. **Альтернативно з docker-compose:**
```bash
docker-compose up --build
```

5. **Перевірка роботи:**
- Відкрийте браузер: `http://localhost:8000`
- API документація: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

3. **Доступ до сервісу:**
Відкрийте `http://localhost:8000`

## 📊 Підготовка даних для тренування

Для тренування власної моделі потрібно підготувати дані:

1. **Створіть папки для даних:**
```bash
mkdir -p data/physical_receipts data/screenshot_receipts
```

2. **Додайте зображення:**
   - `data/physical_receipts/` - фотографії справжніх паперових чеків
   - `data/screenshot_receipts/` - знімки екрана чеків з різних додатків/сайтів

3. **Рекомендації щодо даних:**
   - Мінімум 100-200 зображень кожного класу
   - Різноманітність: різні освітлення, кути, якість
   - Формати: JPEG, PNG
   - Розмір: будь-який (автоматично масштабується до 224x224)

## 🎯 Тренування моделі

### Базове тренування
```bash
python train.py
```

### Тренування з параметрами
```bash
python train.py \
    --physical-receipts data/physical_receipts \
    --screenshot-receipts data/screenshot_receipts \
    --epochs 30 \
    --batch-size 32 \
    --lr 0.001 \
    --save-path models/best_model.pth
```

### Параметри тренування:
- `--physical-receipts`: Папка з фото паперових чеків (за замовчуванням: `data/physical_receipts`)
- `--screenshot-receipts`: Папка зі знімками екрана (за замовчуванням: `data/screenshot_receipts`)
- `--epochs`: Кількість епох (за замовчуванням: 20)
- `--batch-size`: Розмір батча (за замовчуванням: 16)
- `--lr`: Швидкість навчання (за замовчуванням: 0.001)
- `--save-path`: Шлях для збереження моделі (за замовчуванням: `models/best_model.pth`)

## 🔌 API Documentation

### POST /predict

Аналіз зображення чека на предмет того, чи є це знімок екрана.

**Параметри:**
- `file` (multipart/form-data): Файл зображення (JPEG/PNG, макс. 10MB)

**Відповідь:**
```json
{
  "probability": 0.8234,
  "is_screenshot": true,
  "confidence": "high"
}
```

**Приклад використання з curl:**
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@receipt.jpg"
```

**Приклад відповіді згідно вимог:**
```json
{
  "probability": 0.85
}
```

**Поля відповіді:**
- `probability` (float): Ймовірність що це знімок екрана [0.0-1.0]
- `is_screenshot` (bool): True якщо ймовірність > 0.5
- `confidence` (str): Рівень впевненості ("high", "medium", "low")

### GET /health

Перевірка стану сервісу.

**Відповідь:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cpu"
}
```

## 🧪 Приклади використання

### cURL приклади

**Аналіз зображення:**
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@path/to/your/receipt.jpg"
```

**Перевірка стану:**
```bash
curl -X GET "http://localhost:8000/health"
```

### Python приклад

```python
import requests

# Аналіз зображення
with open('receipt.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/predict', files=files)
    result = response.json()
    print(f"Ймовірність знімка екрана: {result['probability']:.2%}")
```

### JavaScript приклад

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('/predict', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log('Ймовірність:', data.probability);
    console.log('Це знімок екрана:', data.is_screenshot);
});
```

## 🏗️ Архітектура моделі

- **Базова архітектура:** ResNet18 (pretrained on ImageNet)
- **Модифікації:** 
  - Заміна останнього FC шару на Linear(512, 1)
  - Додавання Sigmoid активації
- **Трансформації даних:**
  - Resize до 224x224
  - Нормалізація за ImageNet статистикою
  - Аугментація: RandomHorizontalFlip, RandomRotation, ColorJitter
- **Функція втрат:** Binary Cross Entropy Loss
- **Оптимізатор:** Adam
- **Early stopping** з терпінням 5 епох

## 🛠️ Розробка

### Запуск в режимі розробки
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Тестування API
Після запуску сервера документація доступна за адресою:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Логування
Всі компоненти використовують Python logging. Логи включають:
- Інформацію про завантаження моделі
- Деталі обробки запитів
- Помилки та попередження

## 📋 Вимоги до системи

- Python 3.9-3.11
- RAM: мінімум 2GB (рекомендовано 4GB)
- Диск: 1GB вільного місця
- Опціонально: GPU з CUDA для швидшого тренування

## 🔧 Налаштування

### Змінні середовища
```bash
# Опціональні налаштування
export MODEL_PATH="models/best_model.pth"
export MAX_FILE_SIZE="10485760"  # 10MB в байтах
export LOG_LEVEL="INFO"
```

### Конфігурація Docker
```bash
# Запуск з власною моделлю
docker run -p 8000:8000 -v $(pwd)/models:/app/models receipt-screen-detector

# Запуск з логуванням
docker run -p 8000:8000 -e LOG_LEVEL=DEBUG receipt-screen-detector
```

## 📈 Метрики та оцінка

При тренуванні модель відстежує наступні метрики:
- **Accuracy**: Загальна точність
- **Precision**: Точність для класу "знімок екрана"
- **Recall**: Повнота для класу "знімок екрана"  
- **F1-Score**: Гармонічне середнє precision та recall

## ❗ Поширені проблеми

### Модель не знайдена
Якщо файл `models/best_model.pth` відсутній, сервіс використає модель з випадковими вагами. Запустіть тренування:
```bash
python train.py
```

### Помилка при завантаженні зображення
- Перевірте що файл є валідним зображенням
- Максимальний розмір файлу: 10MB
- Підтримувані формати: JPEG, PNG

### Проблеми з Docker
```bash
# Перевірка логів контейнера
docker logs <container_id>

# Вхід в контейнер для діагностики
docker exec -it <container_id> bash
```

## 🤝 Співпраця

1. Форкніть проєкт
2. Створіть feature branch (`git checkout -b feature/AmazingFeature`)
3. Закомітьте зміни (`git commit -m 'Add AmazingFeature'`)
4. Запушіть в branch (`git push origin feature/AmazingFeature`)
5. Відкрийте Pull Request

## 📄 Ліцензія

Цей проєкт розповсюджується під ліцензією MIT. Дивіться файл `LICENSE` для деталей.

---

**Зроблено з ❤️ використовуючи PyTorch та FastAPI**
