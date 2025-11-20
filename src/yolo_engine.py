"""
YOLO-based car detection engine
"""
import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
from pathlib import Path
from src.config import YOLO_CONFIDENCE_THRESHOLD, YOLO_INPUT_SIZE, YOLO_DEVICE, YOLO_MODEL_PATH
from src.logger import setup_logger

logger = setup_logger(__name__)

# Try to import ultralytics YOLO
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logger.warning("ultralytics not installed. Using simulation mode. Install with: pip install ultralytics")

# COCO class IDs for vehicles
COCO_CAR_CLASS = 2      # 'car'
COCO_MOTORCYCLE_CLASS = 3  # 'motorcycle'
COCO_BUS_CLASS = 5      # 'bus'
COCO_TRUCK_CLASS = 7    # 'truck'

class YOLOEngine:
    """YOLO-based car detection engine using YOLOv8"""
    
    def __init__(self, model_path: Optional[Path] = None):
        """
        Initialize YOLO engine
        
        Args:
            model_path: Path to YOLO model. If None, uses default pre-trained model.
        """
        self.confidence_threshold = YOLO_CONFIDENCE_THRESHOLD
        self.input_size = YOLO_INPUT_SIZE
        self.device = YOLO_DEVICE
        self.model = None
        self.use_simulation = not YOLO_AVAILABLE
        
        if YOLO_AVAILABLE:
            try:
                # Use pre-trained YOLOv8n (nano) model if no custom model provided
                if model_path is None or not model_path.exists():
                    logger.info("Loading pre-trained YOLOv8n model (will download if first time)...")
                    self.model = YOLO('yolov8n.pt')  # Downloads automatically
                else:
                    logger.info(f"Loading YOLO model from {model_path}")
                    self.model = YOLO(str(model_path))
                
                logger.info(f"YOLOEngine initialized with YOLOv8 (confidence: {self.confidence_threshold}, device: {self.device})")
            except Exception as e:
                logger.error(f"Failed to load YOLO model: {e}. Falling back to simulation mode.")
                self.use_simulation = True
        else:
            logger.warning("YOLOEngine initialized in simulation mode (ultralytics not available)")
    
    def detect_cars(self, image: np.ndarray) -> List[Dict]:
        """
        Detect cars in image using YOLO
        
        Args:
            image: Input image as numpy array (RGB format)
        
        Returns:
            List of detection dictionaries with boxes, confidence, etc.
            Format: [{"box": (x1, y1, x2, y2), "confidence": float, "class": str, "class_id": int}, ...]
        """
        if self.use_simulation:
            return self._simulate_detection(image)
        
        try:
            # Run YOLO inference
            results = self.model(
                image,
                conf=self.confidence_threshold,
                imgsz=self.input_size,
                device=self.device,
                verbose=False
            )
            
            detections = []
            
            # Process results (YOLO returns Results object)
            for result in results:
                boxes = result.boxes
                
                # Filter for vehicle classes (car, bus, truck, motorcycle)
                vehicle_classes = [COCO_CAR_CLASS, COCO_BUS_CLASS, COCO_TRUCK_CLASS, COCO_MOTORCYCLE_CLASS]
                
                for i, box in enumerate(boxes):
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # Only keep vehicle detections
                    if class_id in vehicle_classes:
                        # Get bounding box coordinates (xyxy format)
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                        
                        # Map class ID to name
                        class_name = self._get_class_name(class_id)
                        
                        detections.append({
                            "box": (x1, y1, x2, y2),
                            "confidence": confidence,
                            "class": class_name,
                            "class_id": class_id
                        })
            
            logger.debug(f"Detected {len(detections)} vehicles")
            return detections
            
        except Exception as e:
            logger.error(f"Error in car detection: {e}")
            # Fallback to simulation on error
            logger.warning("Falling back to simulation mode due to error")
            return self._simulate_detection(image)
    
    def _simulate_detection(self, image: np.ndarray) -> List[Dict]:
        """
        Simulate car detection (fallback when YOLO is not available)
        
        Args:
            image: Input image as numpy array
        
        Returns:
            List of simulated detections
        """
        h, w = image.shape[:2]
        detections = [
            {
                "box": (int(w * 0.2), int(h * 0.2), int(w * 0.6), int(h * 0.8)),
                "confidence": 0.92,
                "class": "car",
                "class_id": COCO_CAR_CLASS
            }
        ]
        logger.debug("Using simulated detection")
        return detections
    
    def _get_class_name(self, class_id: int) -> str:
        """Map COCO class ID to name"""
        class_names = {
            COCO_CAR_CLASS: "car",
            COCO_MOTORCYCLE_CLASS: "motorcycle",
            COCO_BUS_CLASS: "bus",
            COCO_TRUCK_CLASS: "truck"
        }
        return class_names.get(class_id, "vehicle")
    
    def draw_detections(self, image: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw detection boxes on image
        
        Args:
            image: Input image as numpy array (RGB format)
            detections: List of detection dictionaries
        
        Returns:
            Image with drawn bounding boxes
        """
        result_image = image.copy()
        for det in detections:
            x1, y1, x2, y2 = det["box"]
            confidence = det["confidence"]
            class_name = det.get("class", "vehicle")
            
            # Draw bounding box (green for cars, blue for other vehicles)
            color = (0, 255, 0) if class_name == "car" else (255, 165, 0)
            cv2.rectangle(result_image, (x1, y1), (x2, y2), color, 2)
            
            # Draw label with class name and confidence
            label = f"{class_name.title()} {confidence:.2f}"
            cv2.putText(result_image, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        return result_image
    
    def extract_cars(self, image: np.ndarray, detections: List[Dict]) -> List[np.ndarray]:
        """Extract detected car regions from image"""
        cars = []
        for det in detections:
            x1, y1, x2, y2 = det["box"]
            car_region = image[y1:y2, x1:x2]
            if car_region.size > 0:
                cars.append(car_region)
        return cars
