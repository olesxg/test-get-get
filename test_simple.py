"""
Простий тест API згідно тестового завдання
"""
import requests
import json
from PIL import Image
import io

def test_api():
    """Тестування API endpoint /predict"""
    
    # URL сервісу
    url = "http://127.0.0.1:8009/predict"
    
    # Створюємо тестове зображення
    test_image = Image.new('RGB', (224, 224), color='white')
    
    # Конвертуємо в bytes
    img_byte_arr = io.BytesIO()
    test_image.save(img_byte_arr, format='JPEG')
    img_byte_arr = img_byte_arr.getvalue()
    
    # Відправляємо POST запит
    files = {'file': ('test.jpg', img_byte_arr, 'image/jpeg')}
    
    try:
        response = requests.post(url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API працює!")
            print(f"📊 Результат: {result}")
            
            # Перевіряємо формат відповіді
            if 'probability' in result:
                prob = result['probability']
                if 0.0 <= prob <= 1.0:
                    print(f"✅ Ймовірність: {prob:.3f} ({prob*100:.1f}%)")
                    print("✅ Формат відповіді правильний!")
                else:
                    print("❌ Ймовірність не в діапазоні [0.0, 1.0]")
            else:
                print("❌ Відсутнє поле 'probability'")
        else:
            print(f"❌ Помилка HTTP: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Помилка: {e}")

if __name__ == "__main__":
    print("🧪 Тестування API згідно тестового завдання...")
    test_api()
