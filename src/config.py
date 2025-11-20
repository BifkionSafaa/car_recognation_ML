"""
Configuration settings for the Car Recognition system
"""
import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file if it exists
except ImportError:
    pass  # python-dotenv not installed, skip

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

# Dataset Configuration
# Structure réelle du dataset Stanford Cars:
#   data/dataset_cars/
#     - cars_train/cars_train/  (8144 images d'entraînement)
#     - cars_test/cars_test/    (8041 images de test)
#     - car_devkit/devkit/      (annotations et métadonnées)
DATASET_CARS_DIR = DATA_DIR / "dataset_cars"  # Main Stanford Cars dataset directory
TRAIN_DIR = DATASET_CARS_DIR / "cars_train" / "cars_train"  # Training images directory
TEST_DIR = DATASET_CARS_DIR / "cars_test" / "cars_test"      # Test images directory
DEVKIT_DIR = DATASET_CARS_DIR / "car_devkit" / "devkit"     # Annotations and metadata directory

# Annotation files
CARS_META_PATH = DEVKIT_DIR / "cars_meta.mat"              # Class names metadata
CARS_TRAIN_ANNOS_PATH = DEVKIT_DIR / "cars_train_annos.mat" # Training annotations
CARS_TEST_ANNOS_PATH = DEVKIT_DIR / "cars_test_annos.mat"  # Test annotations

# Alternative: Si vous avez un dataset avec structure train/test simple
# DATASET_DIR = DATA_DIR / "dataset"  # Pour structure: data/dataset/train/ et data/dataset/test/
# TRAIN_DIR = DATASET_DIR / "train"
# TEST_DIR = DATASET_DIR / "test"
VAL_DIR = None  # Validation split peut être créé automatiquement depuis train si nécessaire

# YOLO Settings
YOLO_CONFIDENCE_THRESHOLD = 0.5
YOLO_INPUT_SIZE = 640
YOLO_DEVICE = "cpu"  # Change to 'cuda' for GPU

# CNN Settings
CNN_INPUT_SIZE = (224, 224)
CNN_NUM_CLASSES = 196  # Stanford Cars dataset has 196 classes
CNN_BATCH_SIZE = 32

# Database Configuration
DATABASE_TYPE = os.getenv("DATABASE_TYPE", "sqlite")  # Options: "sqlite", "postgresql", "mysql"
SQLITE_DB_PATH = DATA_DIR / "car_recognition.db"

# PostgreSQL Configuration
POSTGRES_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", ""),
    "database": os.getenv("POSTGRES_DB", "car_recognition"),
}

# MySQL Configuration (legacy)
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

# ML Pipeline Configuration
ML_PIPELINE_CONFIG = {
    "cache": {
        "enabled": True,
        "max_size": 1000,  # Maximum number of cached images
        "ttl": 3600,  # Time to live in seconds (1 hour)
    },
    "performance": {
        "monitoring": True,
        "log_latency": True,
        "history_size": 100  # Number of recent measurements to keep
    },
    "yolo": {
        "confidence_threshold": YOLO_CONFIDENCE_THRESHOLD,
        "input_size": YOLO_INPUT_SIZE,
        "device": YOLO_DEVICE,
    },
    "cnn": {
        "input_size": CNN_INPUT_SIZE,
        "num_classes": CNN_NUM_CLASSES,
        "batch_size": CNN_BATCH_SIZE,
    }
}
