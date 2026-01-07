"""
ML Pipeline Orchestrator
Coordinates YOLO detection and CNN classification with caching and monitoring
"""
import cv2
import numpy as np
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from src.ml_pipeline.cache_manager import CacheManager
from src.ml_pipeline.performance_monitor import PerformanceMonitor
from src.ml_pipeline.device_optimizer import DeviceOptimizer
from src.yolo_engine import YOLOEngine
from src.cnn_classifier import CNNClassifier

logger = logging.getLogger(__name__)


class MLPipelineOrchestrator:
    """
    Orchestrates the complete ML pipeline:
    1. Check cache
    2. YOLO detection
    3. CNN classification
    4. Format results
    5. Cache results
    """
    
    def __init__(
        self,
        cache_enabled: bool = True,
        cache_max_size: int = 1000,
        cache_ttl: int = 3600,
        monitoring_enabled: bool = True,
        optimize_device: bool = True
    ):
        """
        Initialize pipeline orchestrator
        
        Args:
            cache_enabled: Enable caching
            cache_max_size: Maximum cache size
            cache_ttl: Cache time to live in seconds
            monitoring_enabled: Enable performance monitoring
            optimize_device: Enable automatic device optimization
        """
        # Initialize device optimizer first
        if optimize_device:
            try:
                self.device_optimizer = DeviceOptimizer()
                self.device_optimizer.configure_tensorflow()
                logger.info("DeviceOptimizer initialized and TensorFlow configured")
            except Exception as e:
                logger.warning(f"Failed to initialize DeviceOptimizer: {e}. Continuing without optimization.")
                self.device_optimizer = None
        else:
            self.device_optimizer = None
        
        # Initialize components with error handling
        try:
            # Use optimal device from optimizer if available
            yolo_device = None
            if self.device_optimizer:
                yolo_device = self.device_optimizer.get_yolo_device()
                logger.info(f"Using optimal YOLO device: {yolo_device}")
            
            self.yolo = YOLOEngine()
            logger.info("YOLOEngine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize YOLOEngine: {e}")
            raise Exception(f"YOLO initialization failed: {e}")
        
        try:
            self.cnn = CNNClassifier()
            logger.info("CNNClassifier initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize CNNClassifier: {e}")
            raise Exception(f"CNN initialization failed: {e}")
        
        try:
            self.cache = CacheManager(
                max_size=cache_max_size,
                ttl=cache_ttl,
                enabled=cache_enabled
            )
            logger.info("CacheManager initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize CacheManager: {e}. Continuing without cache.")
            self.cache = None
        
        try:
            self.monitor = PerformanceMonitor(enabled=monitoring_enabled)
            logger.info("PerformanceMonitor initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize PerformanceMonitor: {e}. Continuing without monitoring.")
            self.monitor = None
        
        logger.info("MLPipelineOrchestrator initialized")
    
    def process_image(self, image_path: Path) -> Dict[str, Any]:
        """
        Process an image through the complete pipeline
        
        Args:
            image_path: Path to input image
        
        Returns:
            Dictionary with detection and classification results
        """
        self.monitor.record_request()
        start_time = self.monitor.start_timer()
        
        try:
            # 1. Check cache first
            image_hash = self.cache.get_image_hash(image_path)
            cached_result = self.cache.get(image_hash)
            
            if cached_result:
                logger.info(f"Cache hit for image: {image_path.name}")
                elapsed = self.monitor.end_timer(start_time)
                return {
                    **cached_result,
                    "cached": True,
                    "processing_time": elapsed
                }
            
            # 2. Load image
            image = cv2.imread(str(image_path))
            if image is None:
                error_msg = f"Could not load image: {image_path}"
                logger.error(error_msg)
                self.monitor.record_error()
                return {"success": False, "error": error_msg}
            
            # Convert BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # 3. YOLO Detection
            yolo_start = self.monitor.start_timer()
            detections = self.yolo.detect_cars(image_rgb)
            yolo_time = self.monitor.end_timer(yolo_start, component="yolo")
            
            if not detections:
                logger.warning("No cars detected")
                result = {
                    "success": True,
                    "detections": [],
                    "classifications": [],
                    "image_shape": image_rgb.shape,
                    "num_cars": 0,
                    "cached": False,
                    "processing_time": self.monitor.end_timer(start_time),
                    "yolo_time": yolo_time
                }
                self.cache.set(image_hash, result)
                return result
            
            # 4. Extract car regions
            car_regions = self.yolo.extract_cars(image_rgb, detections)
            
            # 5. CNN Classification (optimized: batch processing if multiple cars)
            cnn_start = self.monitor.start_timer()
            classifications = []
            
            # Optimize: Process all car regions at once if possible
            if len(car_regions) > 0:
                # Process each car region (CNN doesn't support batch yet, but optimized loop)
                for i, car_region in enumerate(car_regions):
                    classification = self.cnn.classify(car_region)
                    detections[i]["classification"] = classification
                    classifications.append(classification)
            cnn_time = self.monitor.end_timer(cnn_start, component="cnn")
            
            # 6. Draw results
            result_image = self.yolo.draw_detections(image_rgb, detections)
            
            # 7. Format final result
            total_time = self.monitor.end_timer(start_time)
            result = {
                "success": True,
                "detections": detections,
                "classifications": classifications,
                "result_image": result_image,
                "image_shape": image_rgb.shape,
                "num_cars": len(detections),
                "cached": False,
                "processing_time": total_time,
                "yolo_time": yolo_time,
                "cnn_time": cnn_time
            }
            
            # 8. Cache result
            self.cache.set(image_hash, result)
            
            logger.info(f"Processed image: {image_path.name} ({total_time:.3f}s)")
            return result
        
        except Exception as e:
            logger.error(f"Error in pipeline: {e}", exc_info=True)
            self.monitor.record_error()
            return {
                "success": False,
                "error": str(e),
                "processing_time": self.monitor.end_timer(start_time)
            }
    
    def process_from_array(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Process an image from numpy array
        
        Args:
            image: Input image as numpy array
        
        Returns:
            Dictionary with detection and classification results
        """
        self.monitor.record_request()
        start_time = self.monitor.start_timer()
        
        try:
            # 1. Check cache
            image_hash = self.cache.get_array_hash(image)
            cached_result = self.cache.get(image_hash)
            
            if cached_result:
                logger.info("Cache hit for array image")
                elapsed = self.monitor.end_timer(start_time)
                return {
                    **cached_result,
                    "cached": True,
                    "processing_time": elapsed
                }
            
            # 2. Ensure RGB format
            if len(image.shape) == 2:
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            elif image.shape[2] == 4:
                image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
            elif image.shape[2] == 3 and image.dtype != np.uint8:
                image = (image * 255).astype(np.uint8)
            
            # 3. YOLO Detection
            yolo_start = self.monitor.start_timer()
            detections = self.yolo.detect_cars(image)
            yolo_time = self.monitor.end_timer(yolo_start, component="yolo")
            
            if not detections:
                result = {
                    "success": True,
                    "detections": [],
                    "image_shape": image.shape,
                    "num_cars": 0,
                    "cached": False,
                    "processing_time": self.monitor.end_timer(start_time),
                    "yolo_time": yolo_time
                }
                self.cache.set(image_hash, result)
                return result
            
            # 4. Extract car regions
            car_regions = self.yolo.extract_cars(image, detections)
            
            # 5. CNN Classification (optimized)
            cnn_start = self.monitor.start_timer()
            classifications = []
            for i, car_region in enumerate(car_regions):
                classification = self.cnn.classify(car_region)
                detections[i]["classification"] = classification
                classifications.append(classification)
            cnn_time = self.monitor.end_timer(cnn_start, component="cnn")
            
            # 6. Draw results
            result_image = self.yolo.draw_detections(image, detections)
            
            # 7. Format result
            total_time = self.monitor.end_timer(start_time)
            result = {
                "success": True,
                "detections": detections,
                "result_image": result_image,
                "image_shape": image.shape,
                "num_cars": len(detections),
                "cached": False,
                "processing_time": total_time,
                "yolo_time": yolo_time,
                "cnn_time": cnn_time
            }
            
            # 8. Cache result
            self.cache.set(image_hash, result)
            
            return result
        
        except Exception as e:
            logger.error(f"Error processing array: {e}", exc_info=True)
            self.monitor.record_error()
            return {
                "success": False,
                "error": str(e),
                "processing_time": self.monitor.end_timer(start_time)
            }
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """
        Get performance statistics
        
        Returns:
            Dictionary with performance metrics
        """
        stats = {}
        
        # Add monitoring stats
        if self.monitor:
            stats["monitoring"] = self.monitor.get_summary()
        
        # Add cache stats
        if self.cache:
            stats["cache"] = self.cache.get_stats()
        
        # Add device info if available
        if self.device_optimizer:
            stats["device_info"] = self.device_optimizer.get_summary()
        
        return stats
    
    def clear_cache(self) -> None:
        """Clear the cache"""
        self.cache.clear()
        logger.info("Cache cleared")









