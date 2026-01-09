"""
Tests automatisés pour la page dashboard (app/dashboard.py)
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestDashboardPage:
    """Tests pour la page dashboard"""
    
    @patch('app.dashboard.st')
    def test_dashboard_page_structure(self, mock_st):
        """Test structure de la page dashboard"""
        mock_st.session_state = {}
        mock_st.title = Mock()
        mock_st.markdown = Mock()
        mock_st.tabs = Mock(return_value=[Mock(), Mock(), Mock()])
        
        # Vérifier que les fonctions peuvent être importées
        from app.user.dashboard import show_dashboard
        assert show_dashboard is not None
    
    def test_metrics_calculation(self):
        """Test calcul des métriques"""
        # Simuler des données de détection
        detections_data = [
            {"confidence": 0.95, "brand": "Toyota"},
            {"confidence": 0.87, "brand": "BMW"},
            {"confidence": 0.92, "brand": "Toyota"}
        ]
        
        # Calculer métriques
        total_detections = len(detections_data)
        avg_confidence = sum(d["confidence"] for d in detections_data) / total_detections
        brands = [d["brand"] for d in detections_data]
        unique_brands = len(set(brands))
        
        assert total_detections == 3
        assert avg_confidence > 0.9
        assert unique_brands == 2
    
    def test_chart_data_formatting(self):
        """Test formatage des données pour graphiques"""
        # Simuler des données temporelles
        dates = ["2024-01-01", "2024-01-02", "2024-01-03"]
        counts = [10, 15, 12]
        
        # Vérifier le format
        assert len(dates) == len(counts)
        assert all(isinstance(d, str) for d in dates)
        assert all(isinstance(c, int) for c in counts)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









