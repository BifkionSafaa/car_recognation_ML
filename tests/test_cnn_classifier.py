"""
Tests unitaires pour CNN Classifier
"""
import numpy as np
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cnn_classifier import CNNClassifier
from src.config import CNN_MODEL_PATH, CNN_NUM_CLASSES


class TestCNNClassifier:
    """Tests pour CNNClassifier"""
    
    def setup_method(self):
        """Setup avant chaque test"""
        # Utiliser le modèle par défaut (ResNet50)
        self.cnn = CNNClassifier(model_path=CNN_MODEL_PATH)
    
    def test_initialization(self):
        """Test que CNN s'initialise correctement"""
        assert self.cnn is not None
        assert self.cnn.num_classes == CNN_NUM_CLASSES
        assert len(self.cnn.class_names) == CNN_NUM_CLASSES
    
    def test_classify_with_dummy_image(self):
        """Test classification avec image factice"""
        if self.cnn.model is None:
            pytest.skip("CNN model not available")
        
        dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        
        result = self.cnn.classify(dummy_image)
        
        assert isinstance(result, dict)
        assert "brand" in result
        assert "model" in result
        assert "confidence" in result
        assert result["confidence"] >= 0
        assert result["confidence"] <= 1
    
    def test_classify_batch(self):
        """Test classification en batch"""
        if self.cnn.model is None:
            pytest.skip("CNN model not available")
        
        # Créer batch de 3 images
        batch_images = [
            np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            for _ in range(3)
        ]
        
        results = self.cnn.classify_batch(batch_images)
        
        assert isinstance(results, list)
        assert len(results) == 3
        for result in results:
            assert "brand" in result
            assert "model" in result
            assert "confidence" in result
    
    def test_preprocess_image(self):
        """Test préprocessing d'image"""
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        preprocessed = self.cnn.preprocess_image(dummy_image)
        
        assert preprocessed.shape == (1, 224, 224, 3)
        assert preprocessed.dtype == np.float32
        assert preprocessed.min() >= 0
        assert preprocessed.max() <= 1
    
    def test_classify_different_sizes(self):
        """Test avec différentes tailles d'images"""
        if self.cnn.model is None:
            pytest.skip("CNN model not available")
        
        sizes = [(100, 100), (480, 640), (1920, 1080)]
        
        for h, w in sizes:
            image = np.random.randint(0, 255, (h, w, 3), dtype=np.uint8)
            result = self.cnn.classify(image)
            assert isinstance(result, dict)
            assert "confidence" in result
    
    def test_classify_with_low_confidence(self):
        """Test que les confidences sont valides"""
        if self.cnn.model is None:
            pytest.skip("CNN model not available")
        
        dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        result = self.cnn.classify(dummy_image)
        
        # La confiance doit être entre 0 et 1
        assert 0 <= result["confidence"] <= 1
    
    def test_class_names_loaded(self):
        """Test que les noms de classes sont chargés"""
        assert len(self.cnn.class_names) > 0
        assert all(isinstance(name, str) for name in self.cnn.class_names)
    
    def test_classify_with_invalid_image(self):
        """Test avec image invalide (doit gérer l'erreur)"""
        if self.cnn.model is None:
            pytest.skip("CNN model not available")
        
        # Image avec forme invalide
        invalid_image = np.random.randint(0, 255, (224,), dtype=np.uint8)
        
        try:
            result = self.cnn.classify(invalid_image)
            # Si pas d'erreur, doit retourner un résultat valide
            assert isinstance(result, dict)
        except Exception:
            # C'est OK si ça lève une exception
            pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









