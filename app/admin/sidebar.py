"""
Sidebar spécifique aux administrateurs
"""
import streamlit as st
from app.core.state_manager import StateManager

def render_admin_sidebar():
    """Affiche la sidebar pour les administrateurs"""
    with st.sidebar:
        st.title("👑 Admin Panel")
        st.markdown("---")
        
        # Menu principal admin
        st.markdown("**📊 Tableau de bord**")
        
        main_items = [
            ("📈 Dashboard Admin", "Adashboard"),
            ("👥 Gestion Utilisateurs", "user_manager"),
            ("📊 Analytics Avancés", "analytics"),
            ("📋 Rapports", "reports_admin")
        ]
        
        for label, page_id in main_items:
            if st.button(label, key=f"admin_main_{page_id}", use_container_width=True):
                StateManager.set("admin_page", page_id)
                st.rerun()
        
        st.markdown("---")
        st.markdown("**⚙️ Configuration**")
        
        config_items = [
            ("🔧 Configuration Système", "site_settings"),
            ("🛡️ Sécurité", "Security"),
            ("🔔 Notifications", "Notifications")
        ]
        
        for label, page_id in config_items:
            if st.button(label, key=f"admin_config_{page_id}", use_container_width=True):
                StateManager.set("admin_page", page_id)
                st.rerun()
        
        st.markdown("---")
        
        # Section utilisateur avec switch
        if st.session_state.user_connected and st.session_state.current_user:
            user = st.session_state.current_user
            
            col1, col2 = st.columns([3, 1])
            with col1:
                role_badge = "👑 Admin" if st.session_state.is_admin else "👤 User"
                st.markdown(f"**Connecté :** `{user.get('username', '')}`")
                st.markdown(f"*{role_badge}*")
            with col2:
                if st.button("👤 User", key="switch_to_user", use_container_width=True):
                    StateManager.set("page", "Home")
                    st.rerun()
            
            # Bouton déconnexion
            if st.button("🚪 Déconnexion", use_container_width=True, type="secondary"):
                st.session_state.user_connected = False
                st.session_state.current_user = None
                st.session_state.is_admin = False
                StateManager.set("page", "Home")
                st.rerun()
        
        # Footer
        st.markdown("---")
        st.markdown("*Version administrateur*")
        
        # Version système
        st.caption("v2.1.0 | © 2024 Car Recognition")