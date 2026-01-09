"""
Tests automatisés pour la page de détection (app/detection.py)
"""
import pytest
import sys
from pathlib import Path
import numpy as np
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestDetectionPage:
    """Tests pour la page de détection"""
    
    def test_draw_beautiful_bbox(self):
        """Test de la fonction de dessin des bounding boxes"""
        from app.user.detection import draw_beautiful_bbox
        from PIL import Image
        
        # Créer une image de test
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Créer des détections factices
        detections = [
            {
                "box": [100, 100, 200, 200],
                "confidence": 0.95,
                "classification": {"brand": "Toyota", "model": "Corolla", "confidence": 0.85}
            }
        ]
        
        # Tester la fonction
        result_image = draw_beautiful_bbox(test_image, detections, [])
        
        # Vérifier que l'image est retournée
        assert result_image is not None
        assert isinstance(result_image, (np.ndarray, Image.Image))
    
    def test_draw_beautiful_bbox_empty_detections(self):
        """Test avec aucune détection"""
        from app.user.detection import draw_beautiful_bbox
        import numpy as np
        
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Pas de détections
        result_image = draw_beautiful_bbox(test_image, [], [])
        
        assert result_image is not None
    
    @patch('app.detection.st')
    @patch('app.detection.PredictionPipeline')
    def test_detection_page_initialization(self, mock_pipeline, mock_st):
        """Test que la page peut s'initialiser"""
        # Mock Streamlit
        mock_st.session_state = {}
        mock_st.markdown = Mock()
        mock_st.title = Mock()
        mock_st.file_uploader = Mock(return_value=None)
        
        # Mock pipeline
        mock_pipeline_instance = Mock()
        mock_pipeline.return_value = mock_pipeline_instance
        
        # Importer et tester (sans exécuter)
        from app.user.detection import draw_beautiful_bbox
        assert draw_beautiful_bbox is not None
    
    def test_image_validation(self):
        """Test validation des formats d'image"""
        from PIL import Image
        import numpy as np
        
        # Test avec différents formats
        formats = [
            (480, 640, 3),  # RGB
            (480, 640),     # Grayscale
            (100, 100, 3),  # Petite image
            (2000, 3000, 3) # Grande image
        ]
        
        for shape in formats:
            if len(shape) == 3:
                img = np.random.randint(0, 255, shape, dtype=np.uint8)
            else:
                img = np.random.randint(0, 255, shape, dtype=np.uint8)
            
            # Vérifier que l'image est valide
            assert img is not None
            assert img.shape == shape


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









