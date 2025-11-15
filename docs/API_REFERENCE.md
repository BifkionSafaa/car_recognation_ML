# API Reference

## Core Modules

### YOLOEngine

Handles car detection in images.

\`\`\`python
from src.yolo_engine import YOLOEngine
import cv2

yolo = YOLOEngine()
image = cv2.imread('car.jpg')
detections = yolo.detect_cars(image)
result_image = yolo.draw_detections(image, detections)
\`\`\`

### CNNClassifier

Classifies detected cars by brand and model.

\`\`\`python
from src.cnn_classifier import CNNClassifier

cnn = CNNClassifier()
classification = cnn.classify(car_image)
# Returns: {'brand': 'BMW', 'model': '3 Series', 'confidence': 0.95}
\`\`\`

### PredictionPipeline

Complete end-to-end detection and classification.

\`\`\`python
from src.predict import PredictionPipeline
from pathlib import Path

pipeline = PredictionPipeline()
result = pipeline.predict_image(Path('car_image.jpg'))
# Or from numpy array:
result = pipeline.predict_from_array(image_array)
\`\`\`

### CarRecognitionChatbot

Multi-mode chatbot for car-related queries.

\`\`\`python
from src.chatbot.chatbot_core import CarRecognitionChatbot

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
