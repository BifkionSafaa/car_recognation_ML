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
from src.config import DATASET_CARS_DIR, TRAIN_DIR, TEST_DIR, DEVKIT_DIR, VAL_DIR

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

def validate_dataset_structure() -> Dict[str, Any]:
    """
    Validate that the dataset structure is correct
    
    Returns:
        Dictionary with validation results including:
        - valid: bool - Whether the structure is valid
        - train_exists: bool - Whether train directory exists
        - test_exists: bool - Whether test directory exists
        - val_exists: bool - Whether val directory exists
        - train_count: int - Number of files in train directory
        - test_count: int - Number of files in test directory
        - val_count: int - Number of files in val directory
        - message: str - Status message
    """
    result = {
        "valid": False,
        "train_exists": False,
        "test_exists": False,
        "val_exists": False,
        "train_count": 0,
        "test_count": 0,
        "val_count": 0,
        "message": ""
    }
    
    # Check if dataset directory exists
    if not DATASET_CARS_DIR.exists():
        result["message"] = f"Dataset directory not found: {DATASET_CARS_DIR}"
        return result
    
    # Check train directory
    if TRAIN_DIR.exists():
        result["train_exists"] = True
        # Count files (images) in train directory
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
        result["train_count"] = sum(
            1 for f in TRAIN_DIR.rglob('*') 
            if f.is_file() and f.suffix.lower() in image_extensions
        )
    else:
        result["message"] = f"Train directory not found: {TRAIN_DIR}"
        return result
    
    # Check test directory
    if TEST_DIR.exists():
        result["test_exists"] = True
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
        result["test_count"] = sum(
            1 for f in TEST_DIR.rglob('*') 
            if f.is_file() and f.suffix.lower() in image_extensions
        )
    else:
        result["message"] = f"Test directory not found: {TEST_DIR}"
        return result
    
    # Check val directory (optional)
    if VAL_DIR is not None and VAL_DIR.exists():
        result["val_exists"] = True
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
        result["val_count"] = sum(
            1 for f in VAL_DIR.rglob('*') 
            if f.is_file() and f.suffix.lower() in image_extensions
        )
    
    # Validate structure
    if result["train_exists"] and result["test_exists"]:
        result["valid"] = True
        result["message"] = (
            f"Dataset structure is valid. "
            f"Train: {result['train_count']} images, "
            f"Test: {result['test_count']} images"
        )
        if result["val_exists"]:
            result["message"] += f", Val: {result['val_count']} images"
    else:
        result["message"] = "Dataset structure is incomplete. Missing required directories."
    
    return result
