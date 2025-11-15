"""
CNN-based car brand and model classifier
"""
import cv2
import numpy as np
from typing import Tuple, Dict, List
from pathlib import Path
from src.config import CNN_MODEL_PATH, CNN_INPUT_SIZE, CNN_NUM_CLASSES
from src.logger import setup_logger

logger = setup_logger(__name__)

class CNNClassifier:
    """CNN-based car brand and model classifier (dummy implementation for v1)"""
    
    def __init__(self, model_path: Path = CNN_MODEL_PATH):
        self.model_path = model_path
        self.input_size = CNN_INPUT_SIZE
        self.num_classes = CNN_NUM_CLASSES
        # In production: self.model = tf.keras.models.load_model(model_path)
        self.class_names = self._get_class_names()
        logger.info(f"CNNClassifier initialized with {self.num_classes} classes")
    
    def _get_class_names(self) -> List[str]:
        """Get Stanford Cars dataset class names"""
        # Dummy implementation - in production, load from file
        brands = ["Acura", "Aston Martin", "Audi", "Bentley", "BMW", "Bugatti",
                 "Buick", "Cadillac", "Chevrolet", "Chrysler", "Dodge", "Ferrari",
                 "Fiat", "Ford", "GMC", "Honda", "Hummer", "Hyundai", "Infiniti",
                 "Jeep", "Kia", "Lamborghini", "Land Rover", "Lexus", "Lincoln",
                 "Lotus", "Maserati", "Maybach", "Mazda", "Mercedes", "Mercury",
                 "Mini", "Mitsubishi", "Nissan", "Pontiac", "Porsche", "Ram",
                 "Rolls", "Saab", "Saturn", "Scion", "Seat", "Skoda", "Smart",
                 "Spyker", "Subaru", "Suzuki", "Tesla", "Toyota", "Volkswagen",
                 "Volvo"]
        
        # Each brand has multiple models - create dummy model names
        classes = []
        models_per_brand = CNN_NUM_CLASSES // len(brands)
        for brand in brands:
            for i in range(models_per_brand):
                classes.append(f"{brand} Model {i+1}")
        return classes[:CNN_NUM_CLASSES]
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for CNN"""
        # Resize to model input size
        image_resized = cv2.resize(image, self.input_size)
        # Normalize to [0, 1]
        image_normalized = image_resized.astype(np.float32) / 255.0
        # Add batch dimension
        return np.expand_dims(image_normalized, axis=0)
    
    def classify(self, image: np.ndarray) -> Dict:
        """
        Classify car brand and model
        
        Args:
            image: Car image as numpy array
        
        Returns:
            Classification results with brand, model, confidence
        
        Note: This is a placeholder implementation. 
        For real classification, you need to:
        1. Train a CNN model on the Stanford Cars dataset
        2. Load the trained model here
        3. Replace the dummy prediction with actual model inference
        """
        try:
            # Check if model file exists
            if not self.model_path.exists():
                logger.warning("CNN model not found. Classification disabled.")
                return {
                    "brand": "Non disponible",
                    "model": "Modèle CNN non entraîné",
                    "confidence": 0.0,
                    "class_id": -1,
                    "note": "La classification nécessite un modèle CNN entraîné. Actuellement, seule la détection YOLO fonctionne."
                }
            
            # In production: prediction = self.model.predict(preprocessed_image)
            # For now, return "Unknown" instead of random prediction
            logger.warning("CNN model not loaded. Using placeholder classification.")
            return {
                "brand": "Non disponible",
                "model": "Modèle CNN non chargé",
                "confidence": 0.0,
                "class_id": -1,
                "note": "Pour activer la classification, entraînez le modèle CNN (voir notebooks/03_train_cnn.ipynb)"
            }
        except Exception as e:
            logger.error(f"Error in classification: {e}")
            return {
                "brand": "Unknown",
                "model": "Unknown",
                "confidence": 0.0,
                "class_id": -1
            }
    
    def classify_batch(self, images: List[np.ndarray]) -> List[Dict]:
        """Classify multiple car images"""
        return [self.classify(img) for img in images]
