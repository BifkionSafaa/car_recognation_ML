"""
Utility functions for the Car Recognition system
"""
import json
import pickle
import cv2
import numpy as np
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from src.logger import setup_logger

logger = setup_logger(__name__)

def load_json(file_path: Path) -> Dict:
    """Load JSON file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading JSON from {file_path}: {e}")
        return {}

def save_json(data: Dict, file_path: Path) -> None:
    """Save data to JSON file"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        logger.info(f"JSON saved to {file_path}")
    except Exception as e:
        logger.error(f"Error saving JSON to {file_path}: {e}")

def load_pickle(file_path: Path) -> Any:
    """Load pickle file"""
    try:
        with open(file_path, 'rb') as f:
            return pickle.load(f)
    except Exception as e:
        logger.error(f"Error loading pickle from {file_path}: {e}")
        return None

def save_pickle(data: Any, file_path: Path) -> None:
    """Save data to pickle file"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'wb') as f:
            pickle.dump(data, f)
        logger.info(f"Pickle saved to {file_path}")
    except Exception as e:
        logger.error(f"Error saving pickle to {file_path}: {e}")

def resize_image(image: np.ndarray, target_size: Tuple[int, int]) -> np.ndarray:
    """Resize image to target size"""
    return cv2.resize(image, target_size)

def normalize_image(image: np.ndarray) -> np.ndarray:
    """Normalize image to [0, 1] range"""
    return image.astype(np.float32) / 255.0

def denormalize_image(image: np.ndarray) -> np.ndarray:
    """Denormalize image from [0, 1] to [0, 255] range"""
    return (image * 255).astype(np.uint8)

def get_image_dimensions(image: np.ndarray) -> Tuple[int, int]:
    """Get image height and width"""
    return image.shape[:2]

class PerformanceMetrics:
    """Track and calculate performance metrics"""
    
    def __init__(self):
        self.predictions = []
        self.ground_truths = []
    
    def add(self, prediction: int, ground_truth: int) -> None:
        """Add a prediction-ground truth pair"""
        self.predictions.append(prediction)
        self.ground_truths.append(ground_truth)
    
    def accuracy(self) -> float:
        """Calculate accuracy"""
        if not self.predictions:
            return 0.0
        correct = sum(p == g for p, g in zip(self.predictions, self.ground_truths))
        return correct / len(self.predictions)
    
    def reset(self) -> None:
        """Reset metrics"""
        self.predictions = []
        self.ground_truths = []
