# API Reference

## Core ML Modules

### YOLOEngine

Handles car detection in images using YOLOv8.

\`\`\`python
from src.yolo_engine import YOLOEngine
import cv2
import numpy as np

# Initialize
yolo = YOLOEngine()

# Detect cars in image
image = cv2.imread('car.jpg')
detections = yolo.detect_cars(image)
# Returns: [{'box': [x1, y1, x2, y2], 'confidence': 0.95, 'class': 'car'}, ...]

# Extract car regions
car_regions = yolo.extract_cars(image, detections)

# Draw detections
result_image = yolo.draw_detections(image, detections)
\`\`\`

**Methods**:
- `detect_cars(image: np.ndarray) -> List[Dict]`: Detect cars in image
- `extract_cars(image: np.ndarray, detections: List[Dict]) -> List[np.ndarray]`: Extract car regions
- `draw_detections(image: np.ndarray, detections: List[Dict]) -> np.ndarray`: Draw bounding boxes

---

### CNNClassifier

Classifies detected cars by brand and model using CNN models.

\`\`\`python
from src.cnn_classifier import CNNClassifier
import numpy as np

# Initialize (uses default model from config)
cnn = CNNClassifier()

# Or specify custom model
from src.config import MODELS_DIR
cnn = CNNClassifier(model_path=MODELS_DIR / "car_cnn_efficientnetv2.h5")

# Classify single image
car_image = np.array(...)  # RGB image, any size
classification = cnn.classify(car_image)
# Returns: {'brand': 'BMW', 'model': '3 Series', 'confidence': 0.95}

# Classify batch
batch_images = [img1, img2, img3]
classifications = cnn.classify_batch(batch_images)
# Returns: [{'brand': '...', 'model': '...', 'confidence': ...}, ...]
\`\`\`

**Methods**:
- `classify(image: np.ndarray) -> Dict`: Classify single image
- `classify_batch(images: List[np.ndarray]) -> List[Dict]`: Classify batch of images
- `preprocess_image(image: np.ndarray) -> np.ndarray`: Preprocess image for model

---

### MLPipelineOrchestrator

Complete ML pipeline with caching, monitoring, and optimization.

\`\`\`python
from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
import numpy as np

# Initialize with default settings
pipeline = MLPipelineOrchestrator()

# Or customize
pipeline = MLPipelineOrchestrator(
    cache_enabled=True,
    cache_max_size=1000,
    cache_ttl=3600,
    monitoring_enabled=True,
    optimize_device=True
)

# Process from image path
from pathlib import Path
result = pipeline.process_image(Path('car_image.jpg'))

# Process from numpy array
image = np.array(...)  # RGB image
result = pipeline.process_from_array(image)

# Result structure:
# {
#     'success': True,
#     'detections': [...],
#     'classifications': [...],
#     'result_image': np.ndarray,
#     'num_cars': 2,
#     'processing_time': 0.35,
#     'cached': False
# }

# Get performance stats
stats = pipeline.get_performance_stats()
\`\`\`

**Methods**:
- `process_image(image_path: Path) -> Dict`: Process image from file
- `process_from_array(image: np.ndarray) -> Dict`: Process image from array
- `get_performance_stats() -> Dict`: Get performance statistics
- `get_device_info() -> Dict`: Get device information

---

### PredictionPipeline

High-level interface for end-to-end detection and classification (legacy wrapper).

\`\`\`python
from src.predict import PredictionPipeline
from pathlib import Path
import numpy as np

# Initialize
pipeline = PredictionPipeline()

# Process image file
result = pipeline.predict_image(Path('car_image.jpg'))

# Process from numpy array
result = pipeline.predict_from_array(image_array)
\`\`\`

**Note**: This is a wrapper around `MLPipelineOrchestrator` for backward compatibility.

---

## Chatbot Modules

### CarRecognitionChatbot

Multi-mode chatbot for car-related queries.

chatbot = CarRecognitionChatbot()
response = chatbot.process_message("Tell me about BMW 3 Series")
print(response['response'])
\`\`\`

## Database

### DatabaseManager

\`\`\`python
from app.database import DatabaseManager

db = DatabaseManager()

# Insert detection
detection_id = db.insert_detection(
    'image.jpg',
    'Toyota',
    'Corolla',
    0.92
)

# Get history
detections = db.get_detection_history(limit=50)
chat_history = db.get_chat_history(limit=50)
\`\`\`

## Utility Functions

### Image Processing

\`\`\`python
from src.utils import resize_image, normalize_image, load_pickle, save_pickle

# Resize
resized = resize_image(image, (224, 224))

# Normalize
normalized = normalize_image(image)

# Pickle
save_pickle(data, 'model_state.pkl')
data = load_pickle('model_state.pkl')
\`\`\`

## Configuration

\`\`\`python
from src.config import *

# Model paths
print(YOLO_MODEL_PATH)
print(CNN_MODEL_PATH)

# Settings
print(YOLO_CONFIDENCE_THRESHOLD)
print(CNN_INPUT_SIZE)
print(DATABASE_TYPE)
\`\`\`

## Logging

\`\`\`python
from src.logger import setup_logger

logger = setup_logger(__name__)
logger.info("Application started")
logger.error("An error occurred")
logger.warning("Warning message")
