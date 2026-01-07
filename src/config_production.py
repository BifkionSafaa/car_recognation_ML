"""
Configuration pour environnement de production
"""
import os
from pathlib import Path
from src.config import (
    PROJECT_ROOT, MODELS_DIR, LOGS_DIR,
    CNN_MODEL_PATH, YOLO_MODEL_PATH
)

# Environment
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")

# Production-specific settings
PRODUCTION_CONFIG = {
    # Logging
    "log_level": os.getenv("LOG_LEVEL", "WARNING"),  # Moins verbeux en production
    "log_file": LOGS_DIR / "production.log",
    "log_max_bytes": 10 * 1024 * 1024,  # 10 MB
    "log_backup_count": 5,
    
    # Performance
    "enable_cache": True,
    "cache_max_size": 5000,  # Plus grand cache en production
    "cache_ttl": 7200,  # 2 heures
    
    # Monitoring
    "enable_monitoring": True,
    "monitoring_interval": 60,  # Check toutes les 60 secondes
    "alert_on_high_latency": True,
    "high_latency_threshold": 5.0,  # 5 secondes
    
    # Model selection (automatique selon disponibilité)
    "preferred_cnn_model": "efficientnetv2",  # Préférer EfficientNetV2 si disponible
    "fallback_cnn_model": "resnet50",  # Fallback vers ResNet50
    
    # Streamlit
    "streamlit_server_port": int(os.getenv("STREAMLIT_PORT", "8501")),
    "streamlit_server_address": os.getenv("STREAMLIT_ADDRESS", "0.0.0.0"),
    "streamlit_enable_cors": True,
    "streamlit_enable_xsrf_protection": True,
    
    # Security
    "max_upload_size": 50 * 1024 * 1024,  # 50 MB
    "rate_limiting": True,
    "rate_limit_per_minute": 60,
}

# Model paths (détection automatique)
def get_best_cnn_model():
    """
    Retourne le meilleur modèle CNN disponible
    Priorité: EfficientNetV2 > EfficientNet-B7 > ResNet50
    """
    efficientnetv2_path = MODELS_DIR / "car_cnn_efficientnetv2.h5"
    efficientnet_b7_path = MODELS_DIR / "car_cnn_efficientnet.h5"
    resnet50_path = MODELS_DIR / "car_cnn.h5"
    
    if efficientnetv2_path.exists():
        return efficientnetv2_path, "EfficientNetV2-Large"
    elif efficientnet_b7_path.exists():
        return efficientnet_b7_path, "EfficientNet-B7"
    elif resnet50_path.exists():
        return resnet50_path, "ResNet50"
    else:
        return None, None

# Auto-detect best model
BEST_CNN_MODEL_PATH, BEST_CNN_MODEL_NAME = get_best_cnn_model()

if BEST_CNN_MODEL_PATH:
    print(f"✅ Production: Using {BEST_CNN_MODEL_NAME} model")
else:
    print("⚠️  Production: No CNN model found!")



