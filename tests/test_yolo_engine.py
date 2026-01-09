"""
Tests unitaires pour YOLO Engine
"""
import numpy as np
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.yolo_engine import YOLOEngine


class TestYOLOEngine:
    """Tests pour YOLOEngine"""
    
    def setup_method(self):
        """Setup avant chaque test"""
        self.yolo = YOLOEngine()
    
    def test_initialization(self):
        """Test que YOLO s'initialise correctement"""
        assert self.yolo is not None
        assert self.yolo.confidence_threshold >= 0
        assert self.yolo.confidence_threshold <= 1
    
    def test_detect_cars_with_dummy_image(self):
        """Test détection avec image factice"""
        # Créer une image factice (RGB)
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        detections = self.yolo.detect_cars(dummy_image)
        
        assert isinstance(detections, list)
        # Même si aucune voiture n'est détectée, la liste doit exister
        if len(detections) > 0:
            detection = detections[0]
            assert "box" in detection
            assert "confidence" in detection
            assert "class" in detection
            assert detection["confidence"] >= 0
            assert detection["confidence"] <= 1
    
    def test_detect_cars_with_small_image(self):
        """Test avec petite image"""
        small_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        detections = self.yolo.detect_cars(small_image)
        assert isinstance(detections, list)
    
    def test_detect_cars_with_large_image(self):
        """Test avec grande image"""
        large_image = np.random.randint(0, 255, (2000, 3000, 3), dtype=np.uint8)
        detections = self.yolo.detect_cars(large_image)
        assert isinstance(detections, list)
    
    def test_detect_cars_with_grayscale(self):
        """Test avec image en niveaux de gris (doit être convertie)"""
        gray_image = np.random.randint(0, 255, (480, 640), dtype=np.uint8)
        # Convertir en RGB
        rgb_image = np.stack([gray_image] * 3, axis=-1)
        detections = self.yolo.detect_cars(rgb_image)
        assert isinstance(detections, list)
    
    def test_detect_cars_empty_image(self):
        """Test avec image vide (doit gérer l'erreur)"""
        empty_image = np.zeros((0, 0, 3), dtype=np.uint8)
        try:
            detections = self.yolo.detect_cars(empty_image)
            # Si pas d'erreur, doit retourner liste vide
            assert isinstance(detections, list)
        except Exception:
            # C'est OK si ça lève une exception pour image vide
            pass
    
    def test_detect_cars_invalid_shape(self):
        """Test avec forme invalide"""
        invalid_image = np.random.randint(0, 255, (480,), dtype=np.uint8)
        try:
            detections = self.yolo.detect_cars(invalid_image)
            # Si pas d'erreur, doit gérer gracieusement
            assert isinstance(detections, list)
        except Exception:
            # C'est OK si ça lève une exception
            pass
    
    def test_confidence_threshold(self):
        """Test que le seuil de confiance fonctionne"""
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Test avec seuil bas
        self.yolo.confidence_threshold = 0.1
        detections_low = self.yolo.detect_cars(dummy_image)
        
        # Test avec seuil haut
        self.yolo.confidence_threshold = 0.9
        detections_high = self.yolo.detect_cars(dummy_image)
        
        # Avec seuil bas, on devrait avoir >= détections qu'avec seuil haut
        assert len(detections_low) >= len(detections_high)
        
        # Vérifier que toutes les détections respectent le seuil
        for det in detections_high:
            assert det["confidence"] >= 0.9


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









