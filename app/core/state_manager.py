"""
Global state management for Streamlit application
Manages session_state in a centralized way
"""
import streamlit as st
from typing import Any, Dict, Optional
from pathlib import Path


class StateManager:
    """
    Manages global application state
    Centralizes all session_state operations
    """
    
    @staticmethod
    def init_defaults():
        """Initialize default state values"""
        defaults = {
            # Navigation
            "page": "Home",
            "previous_page": None,
            
            # Pipeline
            "pipeline": None,
            "pipeline_initialized": False,
            
            # Database
            "db_manager": None,
            
            # Detection
            "current_image": None,
            "detection_results": None,
            "uploaded_files": [],
            
            # Chatbot
            "chat_history": [],
            "chat_session_id": None,
            
            # Dashboard
            "dashboard_data": None,
            "last_refresh": None,
            
            # User preferences
            "theme": "light",
            "language": "fr",
            
            # Performance
            "cache_stats": None,
            "performance_stats": None
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        """
        Get a state value
        
        Args:
            key: State key
            default: Default value if key doesn't exist
        
        Returns:
            State value or default
        """
        StateManager.init_defaults()
        return st.session_state.get(key, default)
    
    @staticmethod
    def set(key: str, value: Any) -> None:
        """
        Set a state value
        
        Args:
            key: State key
            value: Value to set
        """
        StateManager.init_defaults()
        st.session_state[key] = value
    
    @staticmethod
    def update(key: str, value: Any) -> None:
        """Alias for set"""
        StateManager.set(key, value)
    
    @staticmethod
    def delete(key: str) -> None:
        """
        Delete a state value
        
        Args:
            key: State key to delete
        """
        if key in st.session_state:
            del st.session_state[key]
    
    @staticmethod
    def clear_all() -> None:
        """Clear all state (except essential)"""
        essential_keys = ["page", "pipeline_initialized"]
        keys_to_delete = [k for k in st.session_state.keys() if k not in essential_keys]
        for key in keys_to_delete:
            del st.session_state[key]
    
    @staticmethod
    def get_pipeline():
        """Get or initialize the ML pipeline"""
        if not StateManager.get("pipeline_initialized"):
            from src.predict import PredictionPipeline
            pipeline = PredictionPipeline()
            StateManager.set("pipeline", pipeline)
            StateManager.set("pipeline_initialized", True)
        return StateManager.get("pipeline")
    
    @staticmethod
    def get_db_manager():
        """Get or initialize the database manager"""
        db_manager = StateManager.get("db_manager")
        if db_manager is None:
            try:
                from app.database import DatabaseManager
                db_manager = DatabaseManager()
                StateManager.set("db_manager", db_manager)
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to initialize DatabaseManager: {e}")
                # Return None instead of raising to allow graceful degradation
                return None
        return db_manager
    
    @staticmethod
    def navigate_to(page: str) -> None:
        """
        Navigate to a page
        
        Args:
            page: Page name to navigate to
        """
        current_page = StateManager.get("page")
        if current_page != page:
            StateManager.set("previous_page", current_page)
            StateManager.set("page", page)
            # Force rerun to update page
            st.rerun()
    
    @staticmethod
    def get_performance_stats() -> Dict:
        """Get performance statistics from pipeline"""
        pipeline = StateManager.get_pipeline()
        if pipeline and hasattr(pipeline, 'get_performance_stats'):
            return pipeline.get_performance_stats()
        return {}









