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
# ✅ MODIFIÉ: Utiliser EfficientNetV2 (91.08%) au lieu de ResNet
CNN_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"
LABEL_ENCODER_PATH = MODELS_DIR / "label_encoder.pkl"

# Dataset Configuration
# Structure réelle du dataset Stanford Cars:
#   data/dataset_cars/
#     - cars_train/cars_train/  (8144 images d'entraînement - ORIGINAL)
#     - cars_train_balanced/cars_train_balanced/  (8232 images équilibrées - NOUVEAU)
#     - cars_test/cars_test/    (8041 images de test)
#     - car_devkit/devkit/      (annotations et métadonnées - ORIGINAL)
#     - car_devkit_balanced/devkit/  (annotations équilibrées - NOUVEAU)
DATASET_CARS_DIR = DATA_DIR / "dataset_cars"  # Main Stanford Cars dataset directory

# NOUVEAU DATASET ÉQUILIBRÉ (parfaitement équilibré: 42 images/classe)
USE_BALANCED_DATASET = True  # Utilise le dataset équilibré (42 images/classe, ratio 1.00x)

if USE_BALANCED_DATASET:
    TRAIN_DIR = DATASET_CARS_DIR / "cars_train_balanced" / "cars_train_balanced"  # Dataset équilibré
    DEVKIT_DIR = DATASET_CARS_DIR / "car_devkit_balanced" / "devkit"  # Annotations équilibrées
    print("✅ Utilisation du dataset ÉQUILIBRÉ (42 images/classe)")
else:
    TRAIN_DIR = DATASET_CARS_DIR / "cars_train" / "cars_train"  # Dataset original
    DEVKIT_DIR = DATASET_CARS_DIR / "car_devkit" / "devkit"  # Annotations originales
    print("ℹ️  Utilisation du dataset ORIGINAL")

TEST_DIR = DATASET_CARS_DIR / "cars_test" / "cars_test"      # Test images directory

# Annotation files
CARS_META_PATH = DEVKIT_DIR / "cars_meta.mat"              # Class names metadata
CARS_TRAIN_ANNOS_PATH = DEVKIT_DIR / "cars_train_annos.mat" # Training annotations
CARS_TEST_ANNOS_PATH = DATASET_CARS_DIR / "car_devkit" / "devkit" / "cars_test_annos.mat"  # Test annotations (toujours depuis original)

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
# ✅ MODIFIÉ: Le modèle sauvegardé (91.08%) a été entraîné avec (384, 384)
CNN_INPUT_SIZE = (384, 384)  # Taille pour EfficientNetV2-Large (modèle sauvegardé)
CNN_NUM_CLASSES = 196  # Stanford Cars dataset has 196 classes
CNN_BATCH_SIZE = 32

# Database Configuration
# PostgreSQL is the only supported database
DATABASE_TYPE = os.getenv("DATABASE_TYPE", "postgresql")

# PostgreSQL Configuration
POSTGRES_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "postgre"),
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