#!/usr/bin/env python3
"""
Швидкий тест для перевірки роботи сервера
"""
import time
import urllib.request
import urllib.error


def check_server(url="http://127.0.0.1:8000", max_attempts=10):
    """Перевірка чи працює сервер"""
    print("🔍 Перевіряю чи запущений сервер...")
    
    for attempt in range(max_attempts):
        try:
            response = urllib.request.urlopen(f"{url}/health", timeout=5)
            if response.status == 200:
                print(f"✅ Сервер працює! URL: {url}")
                print(f"🌐 Веб-інтерфейс: {url}")
                print(f"📚 API документація: {url}/docs")
                return True
        except (urllib.error.URLError, ConnectionError):
            print(f"⏳ Спроба {attempt + 1}/{max_attempts}... Чекаю запуску сервера")
            time.sleep(2)
    
    print("❌ Сервер не відповідає")
    return False


if __name__ == "__main__":
    if check_server():
        print("\n🎉 Готово до тестування!")
        print("\n📋 Як тестувати:")
        print("1. Відкрийте браузер і перейдіть на http://127.0.0.1:8000")
        print("2. Завантажте будь-яке фото через форму")
        print("3. Перегляньте результати")
        print("\n🔧 Альтернативно:")
        print("- python test_api.py  # автоматичний тест")
        print("- python example.py   # приклади використання")
    else:
        print("\n🛠️ Можливі рішення:")
        print("1. Перевірте що всі залежності встановлені:")
        print("   pip install fastapi uvicorn torch torchvision pillow numpy python-multipart")
        print("2. Запустіть сервер вручну:")
        print("   python -m uvicorn app.main:app --reload")
        print("3. Перевірте логи на наявність помилок")
