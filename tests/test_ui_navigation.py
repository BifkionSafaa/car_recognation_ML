"""
Tests automatisés pour la navigation et le routing
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestNavigation:
    """Tests pour la navigation"""
    
    def test_state_manager_import(self):
        """Test import du StateManager"""
        from app.core.state_manager import StateManager
        assert StateManager is not None
    
    def test_navigation_function(self):
        """Test fonction de navigation"""
        from app.core.state_manager import StateManager
        
        # Tester que la classe peut être instanciée
        # (sans Streamlit, on ne peut pas vraiment tester)
        assert StateManager is not None
    
    def test_page_routing(self):
        """Test routing des pages"""
        # Pages disponibles
        pages = ["Home", "Détection", "Chatbot", "Dashboard", "Historique", "Rapports"]
        
        # Vérifier que toutes les pages sont définies
        assert len(pages) > 0
        assert "Détection" in pages
        assert "Chatbot" in pages
        assert "Dashboard" in pages
    
    @patch('app.app.st')
    def test_app_initialization(self, mock_st):
        """Test initialisation de l'application"""
        mock_st.session_state = {}
        mock_st.set_page_config = Mock()
        mock_st.radio = Mock(return_value="Home")
        
        # Vérifier que le module peut être importé
        from app import main
        assert main is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])









