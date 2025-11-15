"""
Script to download pre-trained models
"""
import sys
from pathlib import Path
import urllib.request
from src.logger import setup_logger

logger = setup_logger(__name__)

def download_file(url: str, destination: Path) -> bool:
    """Download file from URL"""
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, destination)
        logger.info(f"Downloaded: {destination}")
        return True
    except Exception as e:
        logger.error(f"Download failed: {e}")
        return False

def main():
    """Download all required models"""
    print("Downloading pre-trained models...")
    
    from src.config import YOLO_MODEL_PATH, CNN_MODEL_PATH
    
    # YOLO model
    print("\n1. Downloading YOLO model...")
    yolo_url = "https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt"
    download_file(yolo_url, YOLO_MODEL_PATH)
    
    print("\nModel download complete!")
    print(f"YOLO: {YOLO_MODEL_PATH}")
    print(f"CNN: {CNN_MODEL_PATH} (train separately)")

if __name__ == "__main__":
    main()
