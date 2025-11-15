"""
Complete prediction pipeline: YOLO detection + CNN classification
"""
import cv2
import numpy as np
from typing import Dict, List, Tuple
from pathlib import Path
from src.yolo_engine import YOLOEngine
from src.cnn_classifier import CNNClassifier
from src.logger import setup_logger

logger = setup_logger(__name__)

class PredictionPipeline:
    """End-to-end car detection and classification pipeline"""
    
    def __init__(self):
        self.yolo = YOLOEngine()
        self.cnn = CNNClassifier()
        logger.info("PredictionPipeline initialized")
    
    def predict_image(self, image_path: Path) -> Dict:
        """
        Complete prediction on an image
        
        Args:
            image_path: Path to input image
        
        Returns:
            Dictionary with detections and classifications
        """
        try:
            # Load image
            image = cv2.imread(str(image_path))
            if image is None:
                logger.error(f"Could not load image: {image_path}")
                return {"success": False, "error": "Invalid image"}
            
            # Convert BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Step 1: YOLO detection
            detections = self.yolo.detect_cars(image_rgb)
            if not detections:
                logger.warning("No cars detected")
                return {
                    "success": True,
                    "detections": [],
                    "image_shape": image_rgb.shape
                }
            
            # Step 2: Extract car regions
            car_regions = self.yolo.extract_cars(image_rgb, detections)
            
            # Step 3: CNN classification
            classifications = []
            for i, car_region in enumerate(car_regions):
                classification = self.cnn.classify(car_region)
                detections[i]["classification"] = classification
                classifications.append(classification)
            
            # Step 4: Draw results
            result_image = self.yolo.draw_detections(image_rgb, detections)
            
            return {
                "success": True,
                "detections": detections,
                "classifications": classifications,
                "result_image": result_image,
                "image_shape": image_rgb.shape,
                "num_cars": len(detections)
            }
        
        except Exception as e:
            logger.error(f"Error in prediction pipeline: {e}")
            return {"success": False, "error": str(e)}
    
    def predict_from_array(self, image: np.ndarray) -> Dict:
        """
        Complete prediction on a numpy array
        
        Args:
            image: Input image as numpy array
        
        Returns:
            Dictionary with detections and classifications
        """
        try:
            # Ensure image is in RGB format
            if len(image.shape) == 2:
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            elif image.shape[2] == 4:
                image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
            elif image.shape[2] == 3 and image.dtype != np.uint8:
                image = (image * 255).astype(np.uint8)
            
            # Step 1: YOLO detection
            detections = self.yolo.detect_cars(image)
            if not detections:
                return {
                    "success": True,
                    "detections": [],
                    "image_shape": image.shape
                }
            
            # Step 2: Extract car regions
            car_regions = self.yolo.extract_cars(image, detections)
            
            # Step 3: CNN classification
            for i, car_region in enumerate(car_regions):
                classification = self.cnn.classify(car_region)
                detections[i]["classification"] = classification
            
            # Step 4: Draw results
            result_image = self.yolo.draw_detections(image, detections)
            
            return {
                "success": True,
                "detections": detections,
                "result_image": result_image,
                "image_shape": image.shape,
                "num_cars": len(detections)
            }
        
        except Exception as e:
            logger.error(f"Error in prediction from array: {e}")
            return {"success": False, "error": str(e)}
