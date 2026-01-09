"""
User sidebar component
"""
import streamlit as st
from app.core.state_manager import StateManager

def render_user_sidebar():
    """✅ Affiche la sidebar utilisateur avec navigation"""
    
    with st.sidebar:
        # Header
        st.markdown("""
        <div style='text-align: center; padding: 20px 0;'>
            <h2 style='color: #6366f1; margin: 0;'>🚗 Car Recognition</h2>
            <p style='color: #64748b; font-size: 0.9em; margin: 5px 0 0 0;'>
                Système de détection intelligent
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # ✅ Récupérer la page actuelle
        current_page = StateManager.get("user_page", "Home")
        
        # Menu items
        menu_items = [
            {"label": "🏠 Home", "page": "Home"},
            {"label": "🔍 Detection", "page": "Detection"},
            {"label": "🤖 Chatbot", "page": "Chatbot"},
            {"label": "⭐ Recommendations", "page": "Recommendations"},
            {"label": "📊 Dashboard", "page": "Dashboard"},
            {"label": "📄 Reports", "page": "Reports"},
            {"label": "🕘 History", "page": "History"},
            {"label": "❓ Aide", "page": "Aide"},
        ]
        
        # ✅ Afficher les boutons de navigation
        for item in menu_items:
            # Déterminer si le bouton est actif
            is_active = (current_page == item["page"])
            
            # Créer le bouton avec le bon type
            if st.button(
                item["label"],
                key=f"user_nav_{item['page']}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                # ✅ IMPORTANT : Mettre à jour SEULEMENT user_page
                StateManager.set("user_page", item["page"])
                st.rerun()
        
        st.markdown("---")
        
        # User info
        current_user = StateManager.get("current_user")
        if current_user:
            st.markdown(f"""
            <div style='text-align: center; padding: 10px; 
                        background: rgba(99, 102, 241, 0.1); 
                        border-radius: 8px; margin: 10px 0;'>
                <div style='font-weight: 600; color: #6366f1;'>
                    {current_user.get('username', 'Utilisateur')}
                </div>
                <div style='font-size: 0.85em; color: #64748b;'>
                    {current_user.get('email', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Logout button
        if st.button("🚪 Déconnexion", use_container_width=True, type="secondary"):
            StateManager.logout()
            st.rerun()