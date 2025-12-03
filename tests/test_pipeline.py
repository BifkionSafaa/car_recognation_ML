"""
Tests for the prediction pipeline
"""
import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.predict import PredictionPipeline
from src.yolo_engine import YOLOEngine
from src.cnn_classifier import CNNClassifier

def test_yolo_engine():
    """Test YOLO engine"""
    yolo = YOLOEngine()
    
    # Create dummy image
    dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    detections = yolo.detect_cars(dummy_image)
    assert isinstance(detections, list)
    # Note: It's normal for YOLO to not detect cars in random images
    # So we just check that it returns a valid list structure
    if len(detections) > 0:
        assert "box" in detections[0]
        assert "confidence" in detections[0]
    print("✓ YOLO engine test passed")

def test_cnn_classifier():
    """Test CNN classifier"""
    cnn = CNNClassifier()
    
    # Create dummy image
    dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    result = cnn.classify(dummy_image)
    assert isinstance(result, dict)
    assert "brand" in result
    assert "model" in result
    assert "confidence" in result
    print("✓ CNN classifier test passed")

def test_pipeline():
    """Test complete pipeline"""
    pipeline = PredictionPipeline()
    
    # Create dummy image array
    dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    result = pipeline.predict_from_array(dummy_image)
    assert result["success"]
    assert "detections" in result
    # result_image is only returned if cars are detected
    # If no cars detected, it's normal that result_image is not in the result
    if result.get("num_cars", 0) > 0:
        assert "result_image" in result
    print("✓ Pipeline test passed")

if __name__ == "__main__":
    test_yolo_engine()
    test_cnn_classifier()
    test_pipeline()
    print("\nAll tests passed!")
