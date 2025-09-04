#!/usr/bin/env python3
"""
Приклади використання Receipt Screen Detector API
"""
import requests
import json
from pathlib import Path
from PIL import Image
import numpy as np


class ReceiptDetectorClient:
    """
    Клієнт для взаємодії з API детектора знімків екрана чеків
    """
    
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        """
        Ініціалізація клієнта
        
        Args:
            base_url: Базовий URL API
        """
        self.base_url = base_url.rstrip('/')
    
    def health_check(self) -> dict:
        """
        Перевірка стану сервісу
        
        Returns:
            Інформація про стан сервісу
        """
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def predict_from_file(self, image_path: str) -> dict:
        """
        Аналіз зображення з файлу
        
        Args:
            image_path: Шлях до файлу зображення
            
        Returns:
            Результат передбачення
        """
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{self.base_url}/predict", files=files)
        
        response.raise_for_status()
        return response.json()
    
    def predict_from_bytes(self, image_bytes: bytes, filename: str = "image.jpg") -> dict:
        """
        Аналіз зображення з байтів
        
        Args:
            image_bytes: Байти зображення
            filename: Ім'я файлу для запиту
            
        Returns:
            Результат передбачення
        """
        files = {'file': (filename, image_bytes, 'image/jpeg')}
        response = requests.post(f"{self.base_url}/predict", files=files)
        
        response.raise_for_status()
        return response.json()


def create_sample_images():
    """
    Створення зразкових зображень для тестування
    """
    print("📸 Створення зразкових зображень...")
    
    # Створюємо папку для зразків
    samples_dir = Path("samples")
    samples_dir.mkdir(exist_ok=True)
    
    # Зразок фото паперового чека
    physical_receipt = np.random.randint(200, 240, (400, 300, 3), dtype=np.uint8)
    # Додаємо текстуру паперу
    texture = np.random.normal(0, 8, physical_receipt.shape)
    physical_receipt = np.clip(physical_receipt + texture, 0, 255).astype(np.uint8)
    
    physical_img = Image.fromarray(physical_receipt)
    physical_path = samples_dir / "physical_receipt_sample.jpg"
    physical_img.save(physical_path)
    
    # Зразок знімка екрана
    screenshot_receipt = np.random.randint(100, 200, (400, 300, 3), dtype=np.uint8)
    # Додаємо піксельну сітку
    screenshot_receipt[::2, :] = np.minimum(screenshot_receipt[::2, :] + 30, 255)
    screenshot_receipt[:, ::2] = np.minimum(screenshot_receipt[:, ::2] + 30, 255)
    
    screenshot_img = Image.fromarray(screenshot_receipt)
    screenshot_path = samples_dir / "screenshot_receipt_sample.jpg"
    screenshot_img.save(screenshot_path)
    
    print(f"✅ Створено: {physical_path}")
    print(f"✅ Створено: {screenshot_path}")
    
    return str(physical_path), str(screenshot_path)


def main():
    """
    Головна функція з прикладами використання
    """
    print("🧾 Приклади використання Receipt Screen Detector")
    print("=" * 60)
    
    # Ініціалізація клієнта
    client = ReceiptDetectorClient()
    
    try:
        # Перевірка стану сервісу
        print("🏥 Перевірка стану сервісу...")
        health = client.health_check()
        print(f"   Статус: {health['status']}")
        print(f"   Модель: {'завантажена' if health['model_loaded'] else 'не завантажена'}")
        print(f"   Пристрій: {health['device']}")
        print()
        
    except Exception as e:
        print(f"❌ Помилка з'єднання з сервісом: {e}")
        print("   Переконайтеся що сервер запущений: uvicorn app.main:app --reload")
        return
    
    # Створення та аналіз зразкових зображень
    try:
        physical_path, screenshot_path = create_sample_images()
        
        print("🔍 Аналіз зразкових зображень...")
        print()
        
        # Аналіз фото паперового чека
        print("📄 Аналіз фото паперового чека:")
        result = client.predict_from_file(physical_path)
        print(f"   Ймовірність знімка екрана: {result['probability']:.1%}")
        print(f"   Класифікація: {'Знімок екрана' if result['is_screenshot'] else 'Паперовий чек'}")
        print(f"   Впевненість: {result['confidence']}")
        print()
        
        # Аналіз знімка екрана
        print("🖥️ Аналіз знімка екрана:")
        result = client.predict_from_file(screenshot_path)
        print(f"   Ймовірність знімка екрана: {result['probability']:.1%}")
        print(f"   Класифікація: {'Знімок екрана' if result['is_screenshot'] else 'Паперовий чек'}")
        print(f"   Впевненість: {result['confidence']}")
        print()
        
        # Приклад роботи з байтами
        print("💾 Приклад роботи з байтами:")
        with open(physical_path, 'rb') as f:
            image_bytes = f.read()
        
        result = client.predict_from_bytes(image_bytes, "receipt_from_bytes.jpg")
        print(f"   Ймовірність знімка екрана: {result['probability']:.1%}")
        print()
        
        print("✨ Усі приклади виконано успішно!")
        print("\n💡 Додаткові приклади:")
        print("   - Відкрийте http://127.0.0.1:8000 для веб-інтерфейсу")
        print("   - Використовуйте test_api.py для автоматичного тестування")
        print("   - Перегляньте документацію API: http://127.0.0.1:8000/docs")
        
    except Exception as e:
        print(f"❌ Помилка при тестуванні: {e}")
    
    finally:
        # Очищення тестових файлів
        for file in ["samples/physical_receipt_sample.jpg", "samples/screenshot_receipt_sample.jpg"]:
            if Path(file).exists():
                Path(file).unlink()
        
        samples_dir = Path("samples")
        if samples_dir.exists() and not any(samples_dir.iterdir()):
            samples_dir.rmdir()


if __name__ == "__main__":
    main()
