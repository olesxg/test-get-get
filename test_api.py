#!/usr/bin/env python3
"""
Приклад тестування API детектора знімків екрана чеків
"""
import requests
import os
from PIL import Image
import numpy as np


def create_test_image(filename: str, is_screenshot: bool = False) -> str:
    """
    Створення тестового зображення
    
    Args:
        filename: Ім'я файлу
        is_screenshot: Чи емулювати знімок екрана
        
    Returns:
        Шлях до створеного файлу
    """
    # Створюємо тестове зображення 300x400
    if is_screenshot:
        # Емуляція знімка екрана (більш контрастне, з артефактами)
        img_array = np.random.randint(50, 255, (400, 300, 3), dtype=np.uint8)
        # Додаємо "пікселізацію" для емуляції екрана
        img_array[::4, :] = 255
        img_array[:, ::4] = 255
    else:
        # Емуляція фото паперового чека (більш природні кольори)
        img_array = np.random.randint(200, 240, (400, 300, 3), dtype=np.uint8)
        # Додаємо "шум" для емуляції фото
        noise = np.random.normal(0, 10, img_array.shape)
        img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
    
    # Створюємо PIL зображення та зберігаємо
    image = Image.fromarray(img_array)
    image.save(filename)
    return filename


def test_api(base_url: str = "http://127.0.0.1:8000"):
    """
    Тестування API endpoints
    
    Args:
        base_url: Базовий URL сервісу
    """
    print("🧪 Тестування API детектора знімків екрана чеків")
    print(f"📡 Базовий URL: {base_url}")
    print("-" * 60)
    
    # 1. Тест health endpoint
    print("1️⃣ Тестування /health...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Статус: {health_data['status']}")
            print(f"🤖 Модель завантажена: {health_data['model_loaded']}")
            print(f"💻 Пристрій: {health_data['device']}")
        else:
            print(f"❌ Помилка: {response.status_code}")
    except Exception as e:
        print(f"❌ Помилка з'єднання: {e}")
        return
    
    print()
    
    # 2. Створення тестових зображень
    print("2️⃣ Створення тестових зображень...")
    physical_receipt = create_test_image("test_physical_receipt.jpg", is_screenshot=False)
    screenshot_receipt = create_test_image("test_screenshot_receipt.jpg", is_screenshot=True)
    print(f"📄 Створено: {physical_receipt}")
    print(f"🖥️ Створено: {screenshot_receipt}")
    print()
    
    # 3. Тест predict endpoint
    test_files = [
        ("Фото паперового чека", physical_receipt),
        ("Знімок екрана", screenshot_receipt)
    ]
    
    for test_name, file_path in test_files:
        print(f"3️⃣ Тестування /predict - {test_name}")
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(f"{base_url}/predict", files=files)
                
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Ймовірність знімка екрана: {result['probability']:.1%}")
                print(f"📊 Класифікація: {'Знімок екрана' if result['is_screenshot'] else 'Паперовий чек'}")
                print(f"🎯 Впевненість: {result['confidence']}")
            else:
                error_data = response.json()
                print(f"❌ Помилка {response.status_code}: {error_data.get('detail', 'Невідома помилка')}")
                
        except Exception as e:
            print(f"❌ Помилка запиту: {e}")
        
        print()
    
    # 4. Тест з неправильним файлом
    print("4️⃣ Тестування з неправильним файлом...")
    try:
        # Створюємо текстовий файл
        with open("test_wrong_file.txt", 'w') as f:
            f.write("Це не зображення!")
        
        with open("test_wrong_file.txt", 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{base_url}/predict", files=files)
        
        if response.status_code != 200:
            error_data = response.json()
            print(f"✅ Правильно відхилено: {error_data.get('detail', 'Невідома помилка')}")
        else:
            print("❌ API не відхилив неправильний файл")
            
    except Exception as e:
        print(f"❌ Помилка тесту: {e}")
    
    # Очищення тестових файлів
    for file in ["test_physical_receipt.jpg", "test_screenshot_receipt.jpg", "test_wrong_file.txt"]:
        if os.path.exists(file):
            os.remove(file)
    
    print("\n🎉 Тестування завершено!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Тестування API детектора знімків екрана")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="URL сервісу")
    
    args = parser.parse_args()
    test_api(args.url)
