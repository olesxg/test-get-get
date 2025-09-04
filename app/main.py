"""
FastAPI веб-сервіс для детекції знімків екрана чеків
"""
import logging
from typing import Dict, Any

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from .model import get_predictor
from .utils import validate_image_file, load_image_from_bytes, format_prediction_response

# Налаштування логування
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Створення FastAPI додатка
app = FastAPI(
    title="Receipt Screen Detector",
    description="API для детекції знімків екрана чеків",
    version="1.0.0"
)

# Підключення статичних файлів
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.on_event("startup")
async def startup_event():
    """
    Ініціалізація при запуску додатка
    """
    logger.info("Запуск сервісу детекції знімків екрана чеків...")
    
    try:
        # Ініціалізація моделі
        predictor = get_predictor()
        logger.info("Модель успішно завантажена")
    except Exception as e:
        logger.error(f"Помилка при ініціалізації моделі: {e}")
        # Продовжуємо роботу з моделлю за замовчуванням


@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Головна сторінка з формою для завантаження фото
    
    Returns:
        HTML сторінка з формою
    """
    try:
        with open("frontend/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(
            content="""
            <html>
                <head><title>Receipt Screen Detector</title></head>
                <body>
                    <h1>Детектор знімків екрана чеків</h1>
                    <p>Frontend файл не знайдено. Використовуйте API endpoint /predict</p>
                    <p>POST /predict - завантажте зображення для аналізу</p>
                </body>
            </html>
            """
        )


@app.post("/predict")
async def predict_screenshot(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Передбачення ймовірності що фото є знімком екрана
    
    Args:
        file: Завантажений файл зображення
        
    Returns:
        Словник з ймовірністю та додатковою інформацією
        
    Raises:
        HTTPException: При помилках валідації або обробки
    """
    logger.info(f"Отримано файл для аналізу: {file.filename}")
    
    try:
        # Читання вмісту файлу
        file_content = await file.read()
        
        # Валідація файлу
        validate_image_file(file_content, file.content_type)
        
        # Завантаження зображення
        image = load_image_from_bytes(file_content)
        
        # Отримання предиктора та виконання передбачення
        predictor = get_predictor()
        probability = predictor.predict(image)
        
        # Форматування відповіді
        response = format_prediction_response(probability)
        
        logger.info(f"Передбачення завершено: {response}")
        return response
        
    except HTTPException:
        # Перепроброс HTTP винятків без змін
        raise
        
    except Exception as e:
        logger.error(f"Неочікувана помилка при аналізі зображення: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутрішня помилка сервера при аналізі зображення"
        )


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """
    Перевірка стану сервісу
    
    Returns:
        Інформація про стан сервісу
    """
    try:
        # Перевірка доступності моделі
        predictor = get_predictor()
        
        return {
            "status": "healthy",
            "model_loaded": predictor.model is not None,
            "device": str(predictor.device)
        }
    except Exception as e:
        logger.error(f"Помилка при перевірці здоров'я: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Запуск сервера розробки...")
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
