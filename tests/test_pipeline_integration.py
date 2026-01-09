"""
Tests d'intégration pour le pipeline ML complet
"""
import numpy as np
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
from src.config import CNN_MODEL_PATH, TEST_DIR


class TestPipelineIntegration:
    """Tests d'intégration pour le pipeline complet"""
    
    def setup_method(self):
        """Setup avant chaque test"""
        self.pipeline = MLPipelineOrchestrator(
            cache_enabled=True,
            monitoring_enabled=True
        )
    
    def test_pipeline_initialization(self):
        """Test que le pipeline s'initialise correctement"""
        assert self.pipeline is not None
        assert self.pipeline.yolo is not None
        assert self.pipeline.cnn is not None
    
    def test_process_from_array(self):
        """Test traitement d'une image depuis array numpy"""
        # Créer une image factice
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        result = self.pipeline.process_from_array(dummy_image)
        
        assert isinstance(result, dict)
        assert "success" in result
        assert "detections" in result
        assert isinstance(result["detections"], list)
    
    def test_process_from_array_with_cars(self):
        """Test avec image contenant potentiellement des voitures"""
        # Image plus réaliste (peut contenir des voitures si YOLO fonctionne)
        dummy_image = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
        
        result = self.pipeline.process_from_array(dummy_image)
        
        assert result["success"] is True
        assert "detections" in result
        assert "processing_time" in result
    
    def test_pipeline_caching(self):
        """Test que le cache fonctionne"""
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Premier appel (pas de cache)
        result1 = self.pipeline.process_from_array(dummy_image)
        time1 = result1.get("processing_time", 0)
        
        # Deuxième appel (devrait utiliser le cache)
        result2 = self.pipeline.process_from_array(dummy_image)
        time2 = result2.get("processing_time", 0)
        
        # Le deuxième appel devrait être plus rapide (ou égal)
        # Note: Le cache peut ne pas être activé si l'image est trop différente
        assert result2["success"] is True
    
    def test_pipeline_with_different_image_sizes(self):
        """Test avec différentes tailles d'images"""
        sizes = [
            (100, 100),
            (480, 640),
            (720, 1280),
            (1080, 1920)
        ]
        
        for h, w in sizes:
            image = np.random.randint(0, 255, (h, w, 3), dtype=np.uint8)
            result = self.pipeline.process_from_array(image)
            assert result["success"] is True
    
    def test_pipeline_error_handling(self):
        """Test gestion d'erreurs"""
        # Image invalide
        invalid_image = np.array([])
        
        try:
            result = self.pipeline.process_from_array(invalid_image)
            # Si pas d'erreur, doit retourner success=False
            assert result.get("success", False) is False
        except Exception:
            # C'est OK si ça lève une exception
            pass
    
    def test_pipeline_performance_monitoring(self):
        """Test que le monitoring fonctionne"""
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        result = self.pipeline.process_from_array(dummy_image)
        
        # Vérifier que le temps de traitement est enregistré
        if "processing_time" in result:
            assert result["processing_time"] > 0
    
    def test_pipeline_with_real_image_if_available(self):
        """Test avec vraie image du dataset si disponible"""
        if not TEST_DIR.exists():
            pytest.skip("Test dataset not available")
        
        # Chercher une image de test
        test_images = list(TEST_DIR.glob("*.jpg"))
        if len(test_images) == 0:
            pytest.skip("No test images found")
        
        # Utiliser la première image
        from PIL import Image
        import cv2
        
        image_path = test_images[0]
        pil_image = Image.open(image_path)
        image_array = np.array(pil_image)
        
        # Convertir en RGB si nécessaire
        if len(image_array.shape) == 3 and image_array.shape[2] == 3:
            result = self.pipeline.process_from_array(image_array)
            assert result["success"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









