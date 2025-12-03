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
            "pipeline_initializing": False,
            "pipeline_init_failed": False,
            "pipeline_error": None,
            "pipeline_error_trace": None,
            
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
        """Get or initialize the ML pipeline with robust error handling"""
        # Check if pipeline already exists and is valid
        existing_pipeline = StateManager.get("pipeline")
        if existing_pipeline is not None:
            return existing_pipeline
        
        # Check if initialization is in progress (to avoid multiple simultaneous initializations)
        if StateManager.get("pipeline_initializing", False):
            return None
        
        # Check if initialization already failed (don't retry immediately)
        if StateManager.get("pipeline_init_failed", False):
            return None
        
        # Mark as initializing
        StateManager.set("pipeline_initializing", True)
        
        try:
            from src.predict import PredictionPipeline
            import logging
            logger = logging.getLogger(__name__)
            
            # Try new architecture first
            try:
                logger.info("Tentative d'initialisation du pipeline (nouvelle architecture)...")
                pipeline = PredictionPipeline(use_new_architecture=True)
                logger.info("✅ Pipeline initialisé avec succès (nouvelle architecture)")
                StateManager.set("pipeline", pipeline)
                StateManager.set("pipeline_initialized", True)
                StateManager.set("pipeline_init_failed", False)
                StateManager.set("pipeline_error", None)
                return pipeline
            except Exception as e:
                import traceback
                error_trace = traceback.format_exc()
                logger.warning(f"⚠️ Nouvelle architecture échouée: {e}. Tentative avec legacy...")
                logger.debug(f"Traceback: {error_trace}")
                
                # Try legacy architecture as fallback
                try:
                    logger.info("Tentative d'initialisation du pipeline (legacy)...")
                    pipeline = PredictionPipeline(use_new_architecture=False)
                    logger.info("✅ Pipeline initialisé avec succès (legacy)")
                    StateManager.set("pipeline", pipeline)
                    StateManager.set("pipeline_initialized", True)
                    StateManager.set("pipeline_init_failed", False)
                    StateManager.set("pipeline_error", None)
                    return pipeline
                except Exception as e2:
                    error_trace2 = traceback.format_exc()
                    logger.error(f"❌ Erreur initialisation legacy: {e2}")
                    logger.error(f"Traceback complet: {error_trace2}")
                    StateManager.set("pipeline", None)
                    StateManager.set("pipeline_initialized", False)
                    StateManager.set("pipeline_init_failed", True)
                    StateManager.set("pipeline_error", str(e2))
                    StateManager.set("pipeline_error_trace", error_trace2)
                    return None
        finally:
            # Always clear the initializing flag
            StateManager.set("pipeline_initializing", False)
    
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









