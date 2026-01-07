"""
Complete prediction pipeline: YOLO detection + CNN classification
Now uses the improved ML Pipeline architecture with caching and monitoring
"""
import cv2
import numpy as np
from typing import Dict, List, Tuple
from pathlib import Path
from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
from src.config import ML_PIPELINE_CONFIG
from src.logger import setup_logger

logger = setup_logger(__name__)

class PredictionPipeline:
    """
    End-to-end car detection and classification pipeline
    Uses the improved ML Pipeline architecture with:
    - Caching for performance
    - Performance monitoring
    - Better error handling
    """
    
    def __init__(self, use_new_architecture: bool = True):
        """
        Initialize prediction pipeline
        
        Args:
            use_new_architecture: Use new ML pipeline architecture (default: True)
        """
        if use_new_architecture:
            try:
                # Use new improved architecture
                cache_config = ML_PIPELINE_CONFIG.get("cache", {})
                perf_config = ML_PIPELINE_CONFIG.get("performance", {})
                
                self.orchestrator = MLPipelineOrchestrator(
                    cache_enabled=cache_config.get("enabled", True),
                    cache_max_size=cache_config.get("max_size", 1000),
                    cache_ttl=cache_config.get("ttl", 3600),
                    monitoring_enabled=perf_config.get("monitoring", True)
                )
                self.use_new_architecture = True
                logger.info("PredictionPipeline initialized with new ML Pipeline architecture")
            except Exception as e:
                logger.warning(f"Failed to initialize new architecture: {e}. Falling back to legacy architecture.")
                # Fallback to legacy architecture
                self._init_legacy_architecture()
        else:
            self._init_legacy_architecture()
    
    def _init_legacy_architecture(self):
        """Initialize legacy architecture (fallback)"""
        from src.yolo_engine import YOLOEngine
        from src.cnn_classifier import CNNClassifier
        try:
            self.yolo = YOLOEngine()
            self.cnn = CNNClassifier()
            self.use_new_architecture = False
            logger.info("PredictionPipeline initialized with legacy architecture")
        except Exception as e:
            logger.error(f"Failed to initialize legacy architecture: {e}")
            raise
    
    def predict_image(self, image_path: Path) -> Dict:
        """
        Complete prediction on an image
        
        Args:
            image_path: Path to input image
        
        Returns:
            Dictionary with detections and classifications
        """
        if self.use_new_architecture:
            # Use new orchestrator with caching and monitoring
            return self.orchestrator.process_image(image_path)
        else:
            # Legacy implementation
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
        if self.use_new_architecture:
            # Use new orchestrator
            return self.orchestrator.process_from_array(image)
        else:
            # Legacy implementation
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
    
    def get_performance_stats(self) -> Dict:
        """
        Get performance statistics (cache hits, latency, etc.)
        Only available with new architecture
        
        Returns:
            Dictionary with performance metrics
        """
        if self.use_new_architecture:
            return self.orchestrator.get_performance_stats()
        else:
            return {"error": "Performance stats only available with new architecture"}
    
    def clear_cache(self) -> None:
        """
        Clear the cache
        Only available with new architecture
        """
        if self.use_new_architecture:
            self.orchestrator.clear_cache()
            logger.info("Cache cleared")
        else:
            logger.warning("Cache clearing only available with new architecture")
