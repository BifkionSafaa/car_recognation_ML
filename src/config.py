"""
Configuration settings for the Car Recognition system
"""
import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
LOGS_DIR = PROJECT_ROOT / "logs"
ASSETS_DIR = PROJECT_ROOT / "app" / "assets"

# Create directories if they don't exist
for directory in [DATA_DIR, MODELS_DIR, LOGS_DIR, ASSETS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ML Configuration
YOLO_MODEL_PATH = MODELS_DIR / "yolo_model.pt"
CNN_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
LABEL_ENCODER_PATH = MODELS_DIR / "label_encoder.pkl"

# YOLO Settings
YOLO_CONFIDENCE_THRESHOLD = 0.5
YOLO_INPUT_SIZE = 640
YOLO_DEVICE = "cpu"  # Change to 'cuda' for GPU

# CNN Settings
CNN_INPUT_SIZE = (224, 224)
CNN_NUM_CLASSES = 196  # Stanford Cars dataset has 196 classes
CNN_BATCH_SIZE = 32

# Database Configuration
DATABASE_TYPE = "sqlite"  # Options: "sqlite", "mysql"
SQLITE_DB_PATH = DATA_DIR / "car_recognition.db"
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DB", "car_recognition"),
}

# Chatbot Configuration
CHATBOT_KNOWLEDGE_BASE = DATA_DIR / "external" / "chatbot_knowledge_base.json"
CAR_SPECS_DB = DATA_DIR / "external" / "car_specs.json"
CAR_REPAIRS_DB = DATA_DIR / "external" / "car_repairs.json"
RECOMMENDATIONS_DB = DATA_DIR / "external" / "car_recommendations.json"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Streamlit Configuration
STREAMLIT_PAGE_TITLE = "Car Recognition System"
STREAMLIT_PAGE_ICON = "🚗"
STREAMLIT_LAYOUT = "wide"
STREAMLIT_THEME = "dark"

# API Configuration
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_IMAGE_FORMATS = {"jpg", "jpeg", "png", "bmp", "webp"}

# Processing Configuration
CONFIDENCE_THRESHOLD = 0.7
MAX_DETECTIONS = 10
