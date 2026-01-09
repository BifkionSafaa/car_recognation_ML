"""
Sidebar component - Gère automatiquement admin/user
"""
import streamlit as st
from app.core.state_manager import StateManager

def render_sidebar():
    """Affiche la sidebar appropriée selon le rôle"""
    
    # Déterminer si c'est un admin ou user
    is_admin = StateManager.get("is_admin", False)
    
    if is_admin:
        render_admin_sidebar()
    else:
        render_user_sidebar()

def render_user_sidebar():
    """Sidebar pour utilisateurs normaux"""
    
    st.title("🚗 Menu Utilisateur")
    
    # Menu items avec icônes
    menu_items = {
        "Home": "🏠",
        "Detection": "🔍", 
        "Chatbot": "🤖",
        "Recommendations": "⭐",
        "Dashboard": "📊",
        "History": "🕘",
        "Aide": "❓"
    }
    
    # Page actuelle
    current_page = StateManager.get("page", "Home")
    
    # Afficher les boutons du menu
    for page_name, icon in menu_items.items():
        is_active = (current_page == page_name)
        
        if st.button(
            f"{icon} {page_name}",
            key=f"user_btn_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            StateManager.set("page", page_name)
            st.rerun()
    
    # Séparateur
    st.markdown("---")
    
    # Informations utilisateur
    user = StateManager.get("current_user")
    if user:
        st.markdown(f"**👤 {user.get('username', 'Utilisateur')}**")
        st.markdown(f"*{user.get('email', '')}*")
    
    # Bouton déconnexion
    if st.button("🚪 Déconnexion", use_container_width=True):
        StateManager.logout()
        st.rerun()

def render_admin_sidebar():
    """Sidebar pour administrateurs"""
    
    st.title("👑 Menu Admin")
    
    # Menu items admin
    menu_items = {
        "Adashboard": "📊 Dashboard",
        "analytics": "📈 Analytics", 
        "user_manager": "👥 Gestion Users",
        "chatbot_manager": "🤖 Chatbot Manager",
        "reports": "📄 Reports",
        "system": "⚙️ System",
        "site_settings": "🌐 Paramètres"
    }
    
    # Page actuelle
    current_page = StateManager.get("page", "Adashboard")
    
    # Sections du menu
    st.markdown("### 📊 Administration")
    admin_pages = ["Adashboard", "analytics", "user_manager", "chatbot_manager"]
    for page_id in admin_pages:
        if page_id in menu_items:
            label = menu_items[page_id]
            is_active = (current_page == page_id)
            
            if st.button(
                label,
                key=f"admin_btn_{page_id}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                StateManager.set("page", page_id)
                st.rerun()
    
    st.markdown("---")
    st.markdown("### ⚙️ Configuration")
    config_pages = ["reports", "system", "site_settings"]
    for page_id in config_pages:
        if page_id in menu_items:
            label = menu_items[page_id]
            is_active = (current_page == page_id)
            
            if st.button(
                label,
                key=f"admin_config_{page_id}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                StateManager.set("page", page_id)
                st.rerun()
    
    # Séparateur
    st.markdown("---")
    
    # Informations admin
    user = StateManager.get("current_user")
    if user:
        st.markdown(f"**👑 {user.get('username', 'Administrateur')}**")
        st.markdown(f"*{user.get('email', '')}*")
    
    # Bouton déconnexion
    if st.button("🚪 Déconnexion", use_container_width=True):
        StateManager.logout()
        st.rerun()