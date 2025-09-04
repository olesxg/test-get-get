#!/usr/bin/env python3
"""
Скрипт для запуску Receipt Screen Detector сервісу
"""
import sys
import logging
from pathlib import Path
import argparse

# Додаємо поточну папку в Python path
sys.path.insert(0, str(Path(__file__).parent))

try:
    import uvicorn
    from app.main import app
except ImportError as e:
    print("❌ Помилка імпорту залежностей!")
    print(f"   Деталі: {e}")
    print("\n💡 Встановіть залежності:")
    print("   pip install -r requirements.txt")
    sys.exit(1)

# Налаштування логування
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """
    Головна функція запуску сервісу
    """
    parser = argparse.ArgumentParser(
        description="Запуск Receipt Screen Detector сервісу"
    )
    
    parser.add_argument(
        "--host", 
        default="127.0.0.1", 
        help="IP адреса для прив'язки сервера (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=8000, 
        help="Порт для сервера (default: 8000)"
    )
    parser.add_argument(
        "--reload", 
        action="store_true", 
        help="Увімкнути автоматичне перезавантаження при змінах коду"
    )
    parser.add_argument(
        "--workers", 
        type=int, 
        default=1, 
        help="Кількість worker процесів (default: 1)"
    )
    parser.add_argument(
        "--log-level", 
        choices=["debug", "info", "warning", "error"], 
        default="info",
        help="Рівень логування (default: info)"
    )
    
    args = parser.parse_args()
    
    logger.info("🧾 Запуск Receipt Screen Detector сервісу...")
    logger.info(f"   URL: http://{args.host}:{args.port}")
    logger.info(f"   API документація: http://{args.host}:{args.port}/docs")
    logger.info(f"   Веб-інтерфейс: http://{args.host}:{args.port}")
    
    if args.reload:
        logger.info("   Режим: Розробка (з автоматичним перезавантаженням)")
    else:
        logger.info(f"   Режим: Production ({args.workers} workers)")
    
    print("\n" + "="*60)
    print("🚀 Сервіс готовий до роботи!")
    print("   Натисніть Ctrl+C для зупинки")
    print("="*60 + "\n")
    
    # Запуск сервера
    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers if not args.reload else 1,
        log_level=args.log_level
    )


if __name__ == "__main__":
    main()
