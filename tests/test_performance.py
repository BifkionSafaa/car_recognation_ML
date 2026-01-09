"""
Tests de performance pour le pipeline ML
"""
import numpy as np
import pytest
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
from src.yolo_engine import YOLOEngine
from src.cnn_classifier import CNNClassifier
from src.config import CNN_MODEL_PATH


class TestPerformance:
    """Tests de performance"""
    
    def setup_method(self):
        """Setup avant chaque test"""
        self.pipeline = MLPipelineOrchestrator(
            cache_enabled=False,  # Désactiver cache pour tests de performance
            monitoring_enabled=True
        )
    
    def test_single_image_latency(self):
        """Test latence pour une seule image"""
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        start_time = time.time()
        result = self.pipeline.process_from_array(dummy_image)
        end_time = time.time()
        
        latency = end_time - start_time
        
        assert result["success"] is True
        assert latency > 0
        # Latence devrait être raisonnable (< 10 secondes sur CPU)
        assert latency < 10.0
    
    def test_batch_processing_performance(self):
        """Test performance en batch"""
        batch_size = 5
        images = [
            np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            for _ in range(batch_size)
        ]
        
        start_time = time.time()
        results = []
        for image in images:
            result = self.pipeline.process_from_array(image)
            results.append(result)
        end_time = time.time()
        
        total_time = end_time - start_time
        avg_time_per_image = total_time / batch_size
        
        assert len(results) == batch_size
        assert all(r["success"] for r in results)
        assert avg_time_per_image > 0
    
    def test_yolo_detection_speed(self):
        """Test vitesse de détection YOLO"""
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        start_time = time.time()
        detections = self.pipeline.yolo.detect_cars(dummy_image)
        end_time = time.time()
        
        yolo_time = end_time - start_time
        
        assert isinstance(detections, list)
        assert yolo_time > 0
        # YOLO devrait être rapide (< 2 secondes)
        assert yolo_time < 2.0
    
    def test_cnn_classification_speed(self):
        """Test vitesse de classification CNN"""
        if self.pipeline.cnn.model is None:
            pytest.skip("CNN model not available")
        
        dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        
        start_time = time.time()
        result = self.pipeline.cnn.classify(dummy_image)
        end_time = time.time()
        
        cnn_time = end_time - start_time
        
        assert isinstance(result, dict)
        assert cnn_time > 0
        # CNN devrait être raisonnable (< 5 secondes sur CPU)
        assert cnn_time < 5.0
    
    def test_throughput(self):
        """Test débit (images par seconde)"""
        num_images = 10
        images = [
            np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            for _ in range(num_images)
        ]
        
        start_time = time.time()
        for image in images:
            self.pipeline.process_from_array(image)
        end_time = time.time()
        
        total_time = end_time - start_time
        throughput = num_images / total_time
        
        assert throughput > 0
        # Au moins 0.1 images/seconde (très conservateur)
        assert throughput >= 0.1
    
    def test_memory_usage(self):
        """Test usage mémoire (approximatif)"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / 1024 / 1024  # MB
        
        # Traiter plusieurs images
        for _ in range(5):
            image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            self.pipeline.process_from_array(image)
        
        mem_after = process.memory_info().rss / 1024 / 1024  # MB
        mem_increase = mem_after - mem_before
        
        # L'augmentation mémoire devrait être raisonnable (< 500 MB)
        assert mem_increase < 500


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









