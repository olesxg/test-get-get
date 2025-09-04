"""
Допоміжні функції для веб-сервісу детекції знімків екрана чеків
"""
import logging
from typing import Optional
import io

from PIL import Image
from fastapi import HTTPException

# Налаштування логування
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Підтримувані формати зображень
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/jpg"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def validate_image_file(file_content: bytes, content_type: Optional[str] = None) -> None:
    """
    Валідація завантаженого файлу зображення
    
    Args:
        file_content: Вміст файлу
        content_type: MIME тип файлу
        
    Raises:
        HTTPException: При невалідному файлі
    """
    # Перевірка розміру файлу
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"Файл занадто великий. Максимальний розмір: {MAX_FILE_SIZE // 1024 // 1024}MB"
        )
    
    # Перевірка MIME типу
    if content_type and content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Непідтримуваний тип файлу. Дозволені: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )


def load_image_from_bytes(file_content: bytes) -> Image.Image:
    """
    Завантаження PIL зображення з байтів
    
    Args:
        file_content: Вміст файлу зображення
        
    Returns:
        PIL зображення
        
    Raises:
        HTTPException: При помилці відкриття зображення
    """
    try:
        image = Image.open(io.BytesIO(file_content))
        
        # Перевірка що це справді зображення
        image.verify()
        
        # Перевантажуємо зображення після verify
        image = Image.open(io.BytesIO(file_content))
        
        return image
        
    except Exception as e:
        logger.error(f"Помилка при відкритті зображення: {e}")
        raise HTTPException(
            status_code=400,
            detail="Неможливо відкрити зображення. Переконайтеся що файл є валідним зображенням."
        )


def format_prediction_response(probability: float) -> dict:
    """
    Форматування відповіді API з передбаченням
    
    Args:
        probability: Ймовірність що це знімок екрана [0.0-1.0]
        
    Returns:
        Словник з форматованою відповіддю
    """
    return {
        "probability": round(probability, 4),
        "is_screenshot": probability > 0.5,
        "confidence": "high" if abs(probability - 0.5) > 0.3 else "medium" if abs(probability - 0.5) > 0.1 else "low"
    }
