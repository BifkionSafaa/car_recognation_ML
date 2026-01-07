"""
Login page component
"""
import streamlit as st
from app.database import DatabaseManager
from app.core.state_manager import StateManager
from app.config_manager import config_manager  # <-- AJOUTER CET IMPORT

def show_login():
    """✅ Affiche le formulaire de connexion"""
    
    # ✅ TITRE DYNAMIQUE - Récupérer le nom du site depuis la configuration
    site_name = config_manager.get('site_name', 'Car Recognition AI')
    
    # Utiliser le titre dynamique
    st.title(f"🔐 Connexion à {site_name}")
    
    # Option: Tu peux aussi ajouter un sous-titre dynamique
    st.markdown(f"**Bienvenue sur la plateforme {site_name}**")
    st.markdown("---")
    
    # Formulaire de connexion
    with st.form("login_form", clear_on_submit=False):
        email = st.text_input("📧 Email", placeholder="votre@email.com")
        password = st.text_input("🔒 Mot de passe", type="password", placeholder="••••••••")
        
        submit = st.form_submit_button("Se connecter", use_container_width=True, type="primary")
    
    # Traitement de la connexion
    if submit:
        # ✅ Validation des champs
        if not email or not password:
            st.error("⚠️ Veuillez remplir tous les champs")
            return
        
        # ✅ Tentative d'authentification
        try:
            db = DatabaseManager()
            user = db.authenticate_user(email, password)
            
            if user is None:
                st.error("❌ Email ou mot de passe incorrect")
                return
            
            # ✅ SUCCÈS : Connecter l'utilisateur
            StateManager.login(user)
            
            # Message de succès
            role_name = "Admin" if user.get("role") == "admin" else "Utilisateur"
            st.success(f"✅ Connexion réussie ! Bienvenue {user.get('username', role_name)}")
            
            # ✅ Recharger l'application pour afficher l'interface
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Erreur de connexion : {str(e)}")
            print(f"Erreur lors de la connexion: {e}")
    
    # ============================================
    # Option d'inscription
    # ============================================
    st.markdown("---")
    
    # Vérifier si les inscriptions sont autorisées
    registration_enabled = config_manager.get('enable_registration', True)
    
    if registration_enabled:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("**Vous n'avez pas de compte ?**")
        with col2:
            if st.button("Créer un compte", key="go_to_register", type="secondary"):
                st.session_state.show_register = True
                st.rerun()
    else:
        st.info("⚠️ **Les inscriptions sont temporairement désactivées**")
        st.markdown("Contactez l'administrateur pour créer un compte.")