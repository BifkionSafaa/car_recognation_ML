"""
Application configuration for Streamlit
Centralized configuration management
"""
from pathlib import Path
from typing import Dict, Any

class AppConfig:
    """Centralized application configuration"""
    
    # Page configuration
    PAGE_TITLE = "Car Recognition System"
    PAGE_ICON = "🚗"
    LAYOUT = "wide"
    INITIAL_SIDEBAR_STATE = "expanded"
    
    # Theme
    DEFAULT_THEME = "light"
    SUPPORTED_THEMES = ["light", "dark"]
    
    # Navigation
    NAV_OPTIONS = {
        "Home": {
            "icon": "🏠",
            "label": "Accueil",
            "page": "home"
        },
        "Detection": {
            "icon": "🔍",
            "label": "Détection",
            "page": "detection"
        },
        "Chatbot": {
            "icon": "💬",
            "label": "Chatbot",
            "page": "chatbot"
        },
        "Dashboard": {
            "icon": "📊",
            "label": "Tableau de bord",
            "page": "dashboard"
        },
        "History": {
            "icon": "📜",
            "label": "Historique",
            "page": "history"
        }
    }
    
    # File upload
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
    ALLOWED_IMAGE_FORMATS = {"jpg", "jpeg", "png", "bmp", "webp"}
    
    # UI Settings
    CARD_STYLE = {
        "padding": "20px",
        "border-radius": "10px",
        "box-shadow": "0 2px 4px rgba(0,0,0,0.1)",
        "margin": "10px 0"
    }
    
    # Colors
    PRIMARY_COLOR = "#667eea"
    SECONDARY_COLOR = "#764ba2"
    SUCCESS_COLOR = "#10b981"
    ERROR_COLOR = "#ef4444"
    WARNING_COLOR = "#f59e0b"
    
    @classmethod
    def get_page_config(cls) -> Dict[str, Any]:
        """Get Streamlit page configuration"""
        return {
            "page_title": cls.PAGE_TITLE,
            "page_icon": cls.PAGE_ICON,
            "layout": cls.LAYOUT,
            "initial_sidebar_state": cls.INITIAL_SIDEBAR_STATE
        }
    
    @classmethod
    def get_nav_items(cls) -> Dict[str, Dict]:
        """Get navigation items"""
        return cls.NAV_OPTIONS













