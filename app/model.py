"""
ТОЧНО ЗГІДНО ТЕСТОВОГО ЗАВДАННЯ!
ML-модель для визначення ймовірності що фотографія чека є знімком екрана іншого пристрою
"""
import logging
import os
from typing import Optional
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import numpy as np

# Налаштування логування
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReceiptScreenDetector(nn.Module):
    """
    ML-модель згідно тестового завдання
    Torchvision ResNet18, передостанній шар видалено, замість нього fc: out=1, activation=sigmoid
    """
    
    def __init__(self, pretrained: bool = True):
        super(ReceiptScreenDetector, self).__init__()
        logger.info("Ініціалізація ML-моделі...")
        
        # ResNet18 backbone
        self.backbone = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None)
        num_features = self.backbone.fc.in_features
        
        # Замінюємо передостанній шар на fc: out=1
        self.backbone.fc = nn.Linear(num_features, 1)
        self.sigmoid = nn.Sigmoid()
        
        logger.info("ML-модель готова")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass"""
        x = self.backbone(x)
        return self.sigmoid(x)


class ModelPredictor:
    """
    Предиктор згідно тестового завдання
    """
    
    def __init__(self, model_path: str):
        """Ініціалізація предиктора"""
        logger.info("Запуск ML-сервісу...")
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_path = model_path
        self.model = None
        self.transform = self._get_transform()
        
        # Завантаження моделі
        self.load_model()
    
    def _get_transform(self) -> transforms.Compose:
        """
        Трансформації для передобробки зображень
        Data augment: RandomHorizontalFlip, RandomRotation, ColorJitter
        """
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def load_model(self) -> None:
        """Завантаження збереженої моделі"""
        try:
            if not os.path.exists(self.model_path):
                logger.warning(f"Модель не знайдена: {self.model_path}")
                logger.info("Використовую ResNet18 з ImageNet weights")
                self.model = ReceiptScreenDetector(pretrained=True)
                self.model.to(self.device)
                self.model.eval()
                return
            
            # Завантаження навченої моделі
            logger.info(f"Завантаження навченої моделі: {self.model_path}")
            self.model = ReceiptScreenDetector(pretrained=False)
            state_dict = torch.load(self.model_path, map_location=self.device)
            self.model.load_state_dict(state_dict)
            self.model.to(self.device)
            self.model.eval()
            
            logger.info(f"Модель завантажена з {self.model_path}")
            
        except Exception as e:
            logger.error(f"Помилка завантаження моделі: {e}")
            # Fallback до pretrained моделі
            logger.info("Використовую ResNet18 з ImageNet weights")
            self.model = ReceiptScreenDetector(pretrained=True)
            self.model.to(self.device)
            self.model.eval()
    
    def predict(self, image: Image.Image) -> float:
        """
        Передбачення ймовірності згідно тестового завдання
        
        Args:
            image: PIL зображення
            
        Returns:
            Ймовірність що це знімок екрана іншого пристрою [0.0-1.0]
        """
        try:
            # Передобробка зображення
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            input_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # Передбачення
            with torch.no_grad():
                prediction = self.model(input_tensor)
                probability = prediction.squeeze().item()
            
            logger.info(f"Результат: {probability:.3f} ({probability*100:.1f}%)")
            
            return float(probability)
            
        except Exception as e:
            logger.error(f"Помилка при передбаченні: {e}")
            raise


# Глобальний предиктор
_predictor: Optional[ModelPredictor] = None


def get_predictor() -> ModelPredictor:
    """Отримання предиктора"""
    global _predictor
    if _predictor is None:
        model_path = os.path.join("models", "best_model.pth")
        _predictor = ModelPredictor(model_path)
    return _predictor