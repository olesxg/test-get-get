import logging
from typing import Optional
import io
from PIL import Image
from fastapi import HTTPException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/jpg"}
MAX_FILE_SIZE = 10 * 1024 * 1024


def validate_image_file(file_content: bytes, content_type: Optional[str] = None) -> None:
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"Файл занадто великий. Максимальний розмір: {MAX_FILE_SIZE // 1024 // 1024}MB"
        )
    
    if content_type and content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Непідтримуваний тип файлу. Дозволені: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )


def load_image_from_bytes(file_content: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(file_content))
        image.verify()
        image = Image.open(io.BytesIO(file_content))
        return image
        
    except Exception as e:
        logger.error(f"Помилка при відкритті зображення: {e}")
        raise HTTPException(
            status_code=400,
            detail="Неможливо відкрити зображення. Переконайтеся що файл є валідним зображенням."
        )


def format_prediction_response(probability: float) -> dict:
    return {
        "probability": round(probability, 4)
    }
