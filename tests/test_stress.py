"""
Tests de stress et charge pour le pipeline ML
"""
import numpy as np
import pytest
import time
from pathlib import Path
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator


class TestStress:
    """Tests de stress"""
    
    def setup_method(self):
        """Setup avant chaque test"""
        self.pipeline = MLPipelineOrchestrator(
            cache_enabled=False,
            monitoring_enabled=True
        )
    
    def test_large_batch(self):
        """Test avec grand batch d'images"""
        batch_size = 20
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
        
        assert len(results) == batch_size
        assert all(r["success"] for r in results)
        assert total_time > 0
    
    def test_concurrent_requests(self):
        """Test requêtes concurrentes"""
        num_requests = 5
        images = [
            np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            for _ in range(num_requests)
        ]
        
        def process_image(image):
            return self.pipeline.process_from_array(image)
        
        start_time = time.time()
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(process_image, img) for img in images]
            results = [future.result() for future in as_completed(futures)]
        end_time = time.time()
        
        total_time = end_time - start_time
        
        assert len(results) == num_requests
        assert all(r["success"] for r in results)
        assert total_time > 0
    
    def test_large_image(self):
        """Test avec très grande image"""
        large_image = np.random.randint(0, 255, (4000, 6000, 3), dtype=np.uint8)
        
        start_time = time.time()
        result = self.pipeline.process_from_array(large_image)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        assert result["success"] is True
        assert processing_time > 0
        # Même pour grande image, devrait être < 30 secondes
        assert processing_time < 30.0
    
    def test_rapid_requests(self):
        """Test requêtes rapides successives"""
        num_requests = 10
        image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        start_time = time.time()
        results = []
        for _ in range(num_requests):
            result = self.pipeline.process_from_array(image)
            results.append(result)
        end_time = time.time()
        
        total_time = end_time - start_time
        
        assert len(results) == num_requests
        assert all(r["success"] for r in results)
        assert total_time > 0
    
    def test_different_image_formats(self):
        """Test avec différents formats d'images"""
        formats = [
            (100, 100, 3),   # Petite
            (480, 640, 3),   # Standard
            (1080, 1920, 3), # HD
            (2160, 3840, 3), # 4K
        ]
        
        for h, w, c in formats:
            image = np.random.randint(0, 255, (h, w, c), dtype=np.uint8)
            result = self.pipeline.process_from_array(image)
            assert result["success"] is True
    
    def test_extended_processing(self):
        """Test traitement étendu (stabilité)"""
        num_images = 50
        images = [
            np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            for _ in range(num_images)
        ]
        
        start_time = time.time()
        results = []
        for i, image in enumerate(images):
            result = self.pipeline.process_from_array(image)
            results.append(result)
            # Vérifier que chaque résultat est valide
            assert result["success"] is True
        end_time = time.time()
        
        total_time = end_time - start_time
        
        assert len(results) == num_images
        assert all(r["success"] for r in results)
        assert total_time > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









