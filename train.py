"""
Скрипт для тренування моделі детекції знімків екрана чеків
"""
import logging
import os
import argparse
from typing import Tuple, Dict, Any
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset, random_split
from torchvision import transforms
from PIL import Image
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

from app.model import ReceiptScreenDetector

# Налаштування логування
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReceiptDataset(Dataset):
    """
    Dataset для завантаження фотографій чеків
    """
    
    def __init__(self, physical_receipts_dir: str, screenshot_receipts_dir: str, transform=None):
        """
        Ініціалізація датасету
        
        Args:
            physical_receipts_dir: Папка з фото паперових чеків (клас 1)
            screenshot_receipts_dir: Папка зі знімками екрана (клас 0)
            transform: Трансформації для зображень
        """
        self.transform = transform
        self.images = []
        self.labels = []
        
        # Завантаження фото паперових чеків (клас 1)
        if os.path.exists(physical_receipts_dir):
            for img_file in Path(physical_receipts_dir).rglob("*"):
                if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                    self.images.append(str(img_file))
                    self.labels.append(1)
        
        # Завантаження знімків екрана (клас 0)
        if os.path.exists(screenshot_receipts_dir):
            for img_file in Path(screenshot_receipts_dir).rglob("*"):
                if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                    self.images.append(str(img_file))
                    self.labels.append(0)
        
        logger.info(f"Завантажено {len(self.images)} зображень:")
        logger.info(f"  - Паперові чеки: {self.labels.count(1)}")
        logger.info(f"  - Знімки екрана: {self.labels.count(0)}")
        
        if len(self.images) == 0:
            logger.warning("Зображення не знайдено! Створюємо демо-дані...")
            self._create_demo_data()
    
    def _create_demo_data(self):
        """Створення демонстраційних даних для тестування"""
        # Створюємо 10 демо-зображень для кожного класу
        for i in range(10):
            # Емулюємо шляхи до зображень
            self.images.append(f"demo_physical_{i}.jpg")
            self.labels.append(0)
            
            self.images.append(f"demo_screenshot_{i}.jpg")
            self.labels.append(1)
    
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        img_path = self.images[idx]
        label = self.labels[idx]
        
        try:
            # Спроба завантажити справжнє зображення
            if os.path.exists(img_path):
                image = Image.open(img_path).convert('RGB')
            else:
                # Створення випадкового зображення для демо
                image = Image.fromarray(
                    np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
                )
            
            if self.transform:
                image = self.transform(image)
            
            return image, torch.tensor(label, dtype=torch.float32)
            
        except Exception as e:
            logger.error(f"Помилка при завантаженні {img_path}: {e}")
            # Повертаємо випадкове зображення як fallback
            image = Image.fromarray(
                np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            )
            if self.transform:
                image = self.transform(image)
            return image, torch.tensor(label, dtype=torch.float32)


def get_transforms() -> Tuple[transforms.Compose, transforms.Compose]:
    """
    Отримання трансформацій для тренування та валідації
    
    Returns:
        Трансформації для тренування та валідації
    """
    train_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomCrop((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(degrees=15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    return train_transform, val_transform


def train_epoch(model: nn.Module, dataloader: DataLoader, criterion: nn.Module, 
                optimizer: optim.Optimizer, device: torch.device) -> float:
    """
    Тренування моделі на одній епосі
    
    Args:
        model: Модель для тренування
        dataloader: DataLoader з тренувальними даними
        criterion: Функція втрат
        optimizer: Оптимізатор
        device: Пристрій для обчислень
        
    Returns:
        Середня втрата на епосі
    """
    model.train()
    total_loss = 0.0
    
    for batch_idx, (data, target) in enumerate(dataloader):
        data, target = data.to(device), target.to(device)
        
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output.squeeze(), target.float())
        loss.backward()
        
        # GRADIENT CLIPPING для стабільності!
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        
        optimizer.step()
        
        total_loss += loss.item()
        
        if batch_idx % 10 == 0:
            logger.info(f"Batch {batch_idx}/{len(dataloader)}, Loss: {loss.item():.4f}")
    
    return total_loss / len(dataloader)


def validate(model: nn.Module, dataloader: DataLoader, criterion: nn.Module, 
            device: torch.device) -> Dict[str, float]:
    """
    Валідація моделі
    
    Args:
        model: Модель для валідації
        dataloader: DataLoader з валідаційними даними
        criterion: Функція втрат
        device: Пристрій для обчислень
        
    Returns:
        Словник з метриками валідації
    """
    model.eval()
    total_loss = 0.0
    predictions = []
    true_labels = []
    
    with torch.no_grad():
        for data, target in dataloader:
            data, target = data.to(device), target.to(device)
            
            output = model(data)
            loss = criterion(output.squeeze(-1), target.float())
            total_loss += loss.item()
            
            # Збереження передбачень для метрик
            pred_probs = output.squeeze().cpu().numpy()
            pred_labels = (pred_probs > 0.5).astype(int)
            predictions.extend(pred_labels.flatten().tolist())
            true_labels.extend(target.cpu().numpy())
    
    # Обчислення метрик
    avg_loss = total_loss / len(dataloader)
    accuracy = accuracy_score(true_labels, predictions)
    precision = precision_score(true_labels, predictions, zero_division=0)
    recall = recall_score(true_labels, predictions, zero_division=0)
    f1 = f1_score(true_labels, predictions, zero_division=0)
    
    return {
        'loss': avg_loss,
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1': f1
    }


def train_model(physical_receipts_dir: str, screenshot_receipts_dir: str, 
                epochs: int = 20, batch_size: int = 16, lr: float = 1e-3,
                save_path: str = "models/best_model.pth") -> None:
    """
    Основна функція тренування моделі
    
    Args:
        physical_receipts_dir: Папка з фото паперових чеків
        screenshot_receipts_dir: Папка зі знімками екрана
        epochs: Кількість епох тренування
        batch_size: Розмір батча
        lr: Швидкість навчання
        save_path: Шлях для збереження кращої моделі
    """
    # Налаштування пристрою
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"Використовується пристрій: {device}")
    
    # Створення трансформацій
    train_transform, val_transform = get_transforms()
    
    # Створення повного датасету
    full_dataset = ReceiptDataset(
        physical_receipts_dir, screenshot_receipts_dir, train_transform
    )
    
    if len(full_dataset) == 0:
        logger.error("Датасет пустий! Перевірте шляхи до папок з даними.")
        return
    
    # Розділення на тренувальну та валідаційну вибірки
    val_size = int(0.2 * len(full_dataset))
    train_size = len(full_dataset) - val_size
    
    train_dataset, val_dataset = random_split(full_dataset, [train_size, val_size])
    
    # Створення валідаційного датасету з іншими трансформаціями
    val_dataset_transformed = ReceiptDataset(
        physical_receipts_dir, screenshot_receipts_dir, val_transform
    )
    val_indices = val_dataset.indices
    val_subset = torch.utils.data.Subset(val_dataset_transformed, val_indices)
    
    # DataLoaders
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_subset, batch_size=batch_size, shuffle=False)
    
    # Створення моделі
    model = ReceiptScreenDetector(pretrained=True).to(device)
    
    # Налаштування тренування
    criterion = nn.BCELoss()  # Binary Cross Entropy для ймовірностей з sigmoid
    # КРАЩИЙ ОПТИМІЗАТОР З REGULARIZATION!
    optimizer = optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)  # L2 regularization
    
    # Early stopping
    best_val_loss = float('inf')
    patience = 5
    patience_counter = 0
    
    # Створення папки для збереження моделі
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    logger.info("Початок тренування...")
    
    for epoch in range(epochs):
        logger.info(f"\nЕпоха {epoch+1}/{epochs}")
        
        # Тренування
        train_loss = train_epoch(model, train_loader, criterion, optimizer, device)
        
        # Валідація
        val_metrics = validate(model, val_loader, criterion, device)
        
        logger.info(f"Тренування - Втрата: {train_loss:.4f}")
        logger.info(f"Валідація - Втрата: {val_metrics['loss']:.4f}, "
                   f"Точність: {val_metrics['accuracy']:.4f}, "
                   f"Precision: {val_metrics['precision']:.4f}, "
                   f"Recall: {val_metrics['recall']:.4f}, "
                   f"F1: {val_metrics['f1']:.4f}")
        
        # Early stopping та збереження кращої моделі
        if val_metrics['loss'] < best_val_loss:
            best_val_loss = val_metrics['loss']
            torch.save(model.state_dict(), save_path)
            logger.info(f"Збережено кращу модель в {save_path}")
            patience_counter = 0
        else:
            patience_counter += 1
            
        if patience_counter >= patience:
            logger.info(f"Early stopping на епосі {epoch+1}")
            break
    
    logger.info("Тренування завершено!")


def main():
    """
    Головна функція для запуску тренування
    """
    parser = argparse.ArgumentParser(description="Тренування моделі детекції знімків екрана чеків")
    
    parser.add_argument(
        "--physical-receipts", 
        type=str, 
        default="data/physical_receipts",
        help="Папка з фото паперових чеків"
    )
    parser.add_argument(
        "--screenshot-receipts", 
        type=str, 
        default="data/screenshot_receipts",
        help="Папка зі знімками екрана чеків"
    )
    parser.add_argument(
        "--epochs", 
        type=int, 
        default=20,
        help="Кількість епох для тренування"
    )
    parser.add_argument(
        "--batch-size", 
        type=int, 
        default=16,
        help="Розмір батча"
    )
    parser.add_argument(
        "--lr", 
        type=float, 
        default=1e-3,
        help="Швидкість навчання"
    )
    parser.add_argument(
        "--save-path", 
        type=str, 
        default="models/best_model.pth",
        help="Шлях для збереження кращої моделі"
    )
    
    args = parser.parse_args()
    
    # Перевірка наявності даних
    if not os.path.exists(args.physical_receipts) and not os.path.exists(args.screenshot_receipts):
        logger.warning("Папки з даними не знайдено. Створіть папки:")
        logger.warning(f"  - {args.physical_receipts} - для фото паперових чеків")
        logger.warning(f"  - {args.screenshot_receipts} - для знімків екрана")
        logger.warning("Тренування буде проведено на демонстраційних даних.")
    
    # Запуск тренування
    train_model(
        physical_receipts_dir=args.physical_receipts,
        screenshot_receipts_dir=args.screenshot_receipts,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        save_path=args.save_path
    )


if __name__ == "__main__":
    main()
