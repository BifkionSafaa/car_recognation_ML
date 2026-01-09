"""
CNN-based car brand and model classifier
"""
import cv2
import numpy as np
from typing import Tuple, Dict, List
from pathlib import Path
from src.config import CNN_MODEL_PATH, CNN_INPUT_SIZE, CNN_NUM_CLASSES, CARS_META_PATH
from src.logger import setup_logger

logger = setup_logger(__name__)

# Try to import TensorFlow
try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    # ✅ CORRECTION: Import preprocess_input pour EfficientNetV2
    try:
        from tensorflow.keras.applications.efficientnet_v2 import preprocess_input as efficientnetv2_preprocess
        EFFICIENTNETV2_AVAILABLE = True
    except ImportError:
        EFFICIENTNETV2_AVAILABLE = False
        efficientnetv2_preprocess = None
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    EFFICIENTNETV2_AVAILABLE = False
    efficientnetv2_preprocess = None
    logger.warning("TensorFlow not installed. CNN classification will be disabled.")

# Try to import scipy for loading metadata
try:
    import scipy.io
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.warning("scipy not installed. Class names will be generic.")

class CNNClassifier:
    """CNN-based car brand and model classifier"""
    
    def __init__(self, model_path: Path = CNN_MODEL_PATH):
        self.model_path = model_path
        self.input_size = CNN_INPUT_SIZE
        self.num_classes = CNN_NUM_CLASSES
        self.model = None
        self.class_names = self._get_class_names()
        
        # Load model if available
        if TENSORFLOW_AVAILABLE and self.model_path.exists():
            try:
                logger.info(f"Loading CNN model from {self.model_path}")
                self.model = load_model(str(self.model_path))
                logger.info(f"✅ CNN model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load CNN model: {e}")
                self.model = None
        else:
            if not TENSORFLOW_AVAILABLE:
                logger.warning("TensorFlow not available. CNN classification disabled.")
            elif not self.model_path.exists():
                logger.warning(f"CNN model not found at {self.model_path}")
        
        logger.info(f"CNNClassifier initialized with {self.num_classes} classes")
    
    def _get_class_names(self) -> List[str]:
        """Get Stanford Cars dataset class names from metadata file"""
        if SCIPY_AVAILABLE and CARS_META_PATH.exists():
            try:
                meta = scipy.io.loadmat(CARS_META_PATH)
                class_names = [name[0] for name in meta['class_names'][0]]
                logger.info(f"✅ Loaded {len(class_names)} class names from metadata")
                return class_names
            except Exception as e:
                logger.warning(f"Failed to load class names from metadata: {e}")
        
        # Fallback to generic names
        logger.warning("Using generic class names (metadata not available)")
        return [f"Class {i}" for i in range(self.num_classes)]
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for CNN"""
        # Resize to model input size
        image_resized = cv2.resize(image, self.input_size)
        
        # ✅ CORRECTION: Utiliser preprocess_input pour EfficientNetV2
        # Vérifier si c'est EfficientNetV2 (basé sur le nom du fichier)
        if EFFICIENTNETV2_AVAILABLE and efficientnetv2_preprocess and "efficientnetv2" in str(self.model_path).lower():
            # EfficientNetV2 nécessite preprocess_input (normalisation spécifique)
            image_rgb = cv2.cvtColor(image_resized, cv2.COLOR_BGR2RGB) if len(image_resized.shape) == 3 else image_resized
            image_normalized = efficientnetv2_preprocess(image_rgb.astype(np.float32))
        else:
            # Ancien preprocessing pour ResNet (normalisation simple)
            image_normalized = image_resized.astype(np.float32) / 255.0
        
        # Add batch dimension
        return np.expand_dims(image_normalized, axis=0)
    
    def _apply_augmentation(self, image: np.ndarray, aug_type: str) -> np.ndarray:
        """Apply a specific augmentation to the image"""
        # Ensure image is in RGB format (OpenCV uses BGR by default)
        if len(image.shape) == 3 and image.shape[2] == 3:
            # Check if it's BGR (OpenCV format) - heuristic: if values are in [0, 255] range
            if image.dtype == np.uint8:
                # Assume BGR and convert to RGB
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                # Already normalized, assume RGB
                image_rgb = image
        else:
            image_rgb = image
        
        if aug_type == "original":
            return image_rgb
        elif aug_type == "flip_horizontal":
            return cv2.flip(image_rgb, 1)
        elif aug_type == "flip_vertical":
            return cv2.flip(image_rgb, 0)
        elif aug_type == "rotate_90":
            return cv2.rotate(image_rgb, cv2.ROTATE_90_CLOCKWISE)
        elif aug_type == "rotate_180":
            return cv2.rotate(image_rgb, cv2.ROTATE_180)
        elif aug_type == "rotate_270":
            return cv2.rotate(image_rgb, cv2.ROTATE_90_COUNTERCLOCKWISE)
        elif aug_type == "brighten":
            # Increase brightness by 20%
            # Convert to uint8 if normalized
            if image_rgb.dtype != np.uint8:
                img_uint8 = (image_rgb * 255).astype(np.uint8)
            else:
                img_uint8 = image_rgb
            hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
            hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.2, 0, 255)
            result = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
            # Convert back to float if original was float
            if image_rgb.dtype != np.uint8:
                result = result.astype(np.float32) / 255.0
            return result
        elif aug_type == "darken":
            # Decrease brightness by 20%
            # Convert to uint8 if normalized
            if image_rgb.dtype != np.uint8:
                img_uint8 = (image_rgb * 255).astype(np.uint8)
            else:
                img_uint8 = image_rgb
            hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
            hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 0.8, 0, 255)
            result = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
            # Convert back to float if original was float
            if image_rgb.dtype != np.uint8:
                result = result.astype(np.float32) / 255.0
            return result
        else:
            return image_rgb
    
    def classify(self, image: np.ndarray, use_tta: bool = True) -> Dict:
        """
        Classify car brand and model
        
        Args:
            image: Car image as numpy array
            use_tta: Use Test Time Augmentation for better accuracy (default: True)
        
        Returns:
            Classification results with brand, model, confidence, top_5_predictions
        """
        try:
            # Check if model is loaded
            if self.model is None:
                if not self.model_path.exists():
                    return {
                        "brand": "Non disponible",
                        "model": "Modèle CNN non entraîné",
                        "confidence": 0.0,
                        "class_id": -1,
                        "top_5": [],
                        "note": "La classification nécessite un modèle CNN entraîné."
                    }
                else:
                    return {
                        "brand": "Non disponible",
                        "model": "Modèle CNN non chargé",
                        "confidence": 0.0,
                        "class_id": -1,
                        "top_5": [],
                        "note": "Erreur lors du chargement du modèle."
                    }
            
            # Test Time Augmentation (TTA) for better generalization
            if use_tta:
                # List of augmentations to apply
                augmentations = [
                    "original",
                    "flip_horizontal",
                    "rotate_90",
                    "rotate_270",
                    "brighten",
                    "darken"
                ]
                
                all_predictions = []
                for aug_type in augmentations:
                    # Apply augmentation
                    augmented_image = self._apply_augmentation(image, aug_type)
                    
                    # Preprocess
                    preprocessed = self.preprocess_image(augmented_image)
                    
                    # Make prediction
                    pred = self.model.predict(preprocessed, verbose=0)
                    all_predictions.append(pred[0])
                
                # Average predictions from all augmentations
                predictions = np.mean(all_predictions, axis=0)
                logger.debug(f"TTA: Averaged {len(augmentations)} predictions")
            else:
                # Standard prediction without TTA
                preprocessed = self.preprocess_image(image)
                predictions = self.model.predict(preprocessed, verbose=0)[0]
            
            predicted_class_id = np.argmax(predictions)
            confidence = float(predictions[predicted_class_id])
            
            # Get class name
            class_name = self.class_names[predicted_class_id] if predicted_class_id < len(self.class_names) else f"Class {predicted_class_id}"
            
            # Parse class name to extract brand and model using utility function
            from src.class_name_parser import parse_class_name
            parsed = parse_class_name(class_name)
            brand = parsed["brand"]
            model = parsed["model"]
            year = parsed.get("year")  # Extract year explicitly
            
            # Debug: Verify year extraction
            logger.info(f"🔍 YEAR EXTRACTION DEBUG: class_name='{class_name}' -> parsed year={year}, parsed dict={parsed}")
            
            # Get top-5 predictions
            top_5_indices = np.argsort(predictions)[-5:][::-1]
            top_5 = []
            for idx in top_5_indices:
                top_5.append({
                    "class_id": int(idx),
                    "class_name": self.class_names[idx] if idx < len(self.class_names) else f"Class {idx}",
                    "confidence": float(predictions[idx])
                })
            
            result = {
                "brand": brand,
                "model": model,
                "year": year,  # Use explicitly extracted year
                "confidence": confidence,
                "class_id": int(predicted_class_id),
                "class_name": class_name,
                "top_5": top_5
            }
            
            # Debug: Verify year in result
            logger.info(f"🔍 RESULT DEBUG: result year={result.get('year')}, brand={result.get('brand')}, model={result.get('model')}")
            
            # Debug: log parsing result for troubleshooting (use INFO level so it's visible)
            logger.info(f"🔍 PARSING DEBUG: '{class_name}' -> brand='{brand}', model='{model}', year={parsed.get('year')}, year_idx={parsed.get('year_idx')}")
            
            # Enrich with external knowledge sources (car_specs.json, Wikipedia)
            try:
                from src.classification_enricher import ClassificationEnricher
                enricher = ClassificationEnricher()
                result = enricher.enrich_classification(result)
            except Exception as e:
                logger.warning(f"Could not enrich classification: {e}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in classification: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                "brand": "Unknown",
                "model": "Unknown",
                "year": None,
                "confidence": 0.0,
                "class_id": -1,
                "top_5": []
            }
    
    def classify_batch(self, images: List[np.ndarray]) -> List[Dict]:
        """Classify multiple car images"""
        return [self.classify(img) for img in images]
