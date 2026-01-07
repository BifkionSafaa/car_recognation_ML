"""
Admin sidebar component - VERSION MINIMALE POUR DEBUG
"""
import streamlit as st
from app.core.state_manager import StateManager

def render_admin_sidebar():
    """✅ Version minimale sans CSS pour tester"""
    
    # ✅ TEST : Afficher un message dans la console
    print("🔧 render_admin_sidebar() appelée")
    
    # ✅ IMPORTANT : Utiliser with st.sidebar
    with st.sidebar:
        
        # ✅ TEST : Afficher du texte simple
        st.write("🧪 SIDEBAR ADMIN - VERSION TEST")
        
        # Header simple
        st.title("👑 Admin Panel")
        st.caption("Tableau de bord administrateur")
        st.markdown("---")
        
        # ✅ Récupérer la page actuelle
        current_page = StateManager.get("admin_page", "Adashboard")
        st.write(f"Page actuelle: **{current_page}**")
        
        st.markdown("---")
        
        # Menu items
        menu_items = [
            {"label": "📊 Dashboard", "page": "Adashboard"},
            {"label": "📈 Analytics", "page": "analytics"},
            {"label": "👥 Gestion Users", "page": "user_manager"},
            {"label": "🤖 Chatbot Manager", "page": "chatbot_manager"},
            {"label": "📄 Reports", "page": "reports"},
            {"label": "⚙️ System", "page": "system"},
            {"label": "🌐 Paramètres", "page": "site_settings"},
        ]
        
        # ✅ Afficher les boutons SANS CSS personnalisé
        for item in menu_items:
            # Déterminer si le bouton est actif
            is_active = (current_page == item["page"])
            
            # Créer le bouton
            if st.button(
                item["label"],
                key=f"admin_nav_{item['page']}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
                disabled=is_active  # Désactiver le bouton actif
            ):
                print(f"🔘 Clic sur: {item['page']}")
                StateManager.set("admin_page", item["page"])
                st.rerun()
        
        st.markdown("---")
        
        # User info
        current_user = StateManager.get("current_user")
        if current_user:
            st.info(f"👤 {current_user.get('username', 'Admin')}")
            st.caption(current_user.get('email', ''))
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Déconnexion", use_container_width=True):
            print("🚪 Déconnexion demandée")
            StateManager.logout()
            st.rerun()
        
        # ✅ TEST : Afficher l'état complet
        with st.expander("🐛 DEBUG STATE"):
            st.json({
                "user_connected": StateManager.get("user_connected"),
                "is_admin": StateManager.get("is_admin"),
                "admin_page": StateManager.get("admin_page"),
                "current_user": StateManager.get("current_user")
            })