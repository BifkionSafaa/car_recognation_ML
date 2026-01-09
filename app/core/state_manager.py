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
    def init_defaults(force: bool = False):
        """
        Initialize default state values
        
        Args:
            force: If True, force reset to defaults (use with caution!)
        """
        defaults = {
            # ✅ AUTH - Variables principales
            "user_connected": False,
            "current_user": None,
            "is_admin": False,
            
            # ✅ NAVIGATION - SEULEMENT 2 variables
            "user_page": "Home",          # Page courante utilisateur
            "admin_page": "Adashboard",   # Page courante admin
            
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
            if key not in st.session_state or force:
                st.session_state[key] = value
    
    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        """Get a state value WITHOUT resetting defaults"""
        return st.session_state.get(key, default)
    
    @staticmethod
    def set(key: str, value: Any) -> None:
        """Set a state value WITHOUT resetting defaults"""
        st.session_state[key] = value
    
    @staticmethod
    def update(key: str, value: Any) -> None:
        """Alias for set"""
        st.session_state[key] = value
    
    @staticmethod
    def delete(key: str) -> None:
        """Delete a state value"""
        if key in st.session_state:
            del st.session_state[key]
    
    @staticmethod
    def clear_all() -> None:
        """Clear all state (for logout)"""
        keys_to_delete = list(st.session_state.keys())
        for key in keys_to_delete:
            del st.session_state[key]
    
    @staticmethod
    def get_pipeline():
        """Get or initialize the ML pipeline with robust error handling"""
        existing_pipeline = StateManager.get("pipeline")
        if existing_pipeline is not None:
            return existing_pipeline
        
        if StateManager.get("pipeline_initializing", False):
            return None
        
        if StateManager.get("pipeline_init_failed", False):
            return None
        
        StateManager.set("pipeline_initializing", True)
        
        try:
            from src.predict import PredictionPipeline
            import logging
            logger = logging.getLogger(__name__)
            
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
                return None
        return db_manager
    
    @staticmethod
    def navigate_to(page: str):
        """Navigate to a specific page based on user role"""
        if StateManager.get("is_admin"):
            StateManager.set("admin_page", page)
        else:
            StateManager.set("user_page", page)
        st.rerun()
    
    @staticmethod
    def get_performance_stats() -> Dict:
        """Get performance statistics from pipeline"""
        pipeline = StateManager.get_pipeline()
        if pipeline and hasattr(pipeline, 'get_performance_stats'):
            return pipeline.get_performance_stats()
        return {}
    
    # ============================================
    # 🔐 Gestion de l'authentification
    # ============================================

    @staticmethod
    def login(user: dict):
        """✅ Connecte un utilisateur et met à jour l'état de session"""
        StateManager.set("user_connected", True)
        StateManager.set("current_user", user)
        StateManager.set("is_admin", user.get("role") == "admin")
        
        # ✅ Définir la page de départ selon le rôle
        if user.get("role") == "admin":
            StateManager.set("admin_page", "Adashboard")
        else:
            StateManager.set("user_page", "Home")

    @staticmethod
    def logout():
        """✅ Déconnecte l'utilisateur et réinitialise l'état"""
        # Nettoyer toutes les données sensibles
        StateManager.set("user_connected", False)
        StateManager.set("current_user", None)
        StateManager.set("is_admin", False)
        
        # Réinitialiser les pages
        StateManager.set("user_page", "Home")
        StateManager.set("admin_page", "Adashboard")
        
        # Optionnel : nettoyer les données utilisateur
        StateManager.set("chat_history", [])
        StateManager.set("detection_results", None)
        StateManager.set("uploaded_files", [])
>>>>>>> khawla
