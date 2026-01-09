import streamlit as st
from app.database import DatabaseManager
import re

def validate_email(email):
    return re.match(r'^[^@]+@[^@]+\.[^@]+$', email) is not None

def show_register():
    st.title("Créer un compte")
    
    # Initialiser un état pour gérer l'affichage après inscription
    if 'registration_success' not in st.session_state:
        st.session_state.registration_success = False
    if 'registered_user' not in st.session_state:
        st.session_state.registered_user = None
    
    # Si l'inscription a réussi, afficher le message de succès
    if st.session_state.registration_success:
        st.success(f"✅ {st.session_state.registered_user['message']}")
        st.balloons()
        
        # Suggestions selon le rôle
        if st.session_state.registered_user['role'] == "admin":
            st.info("💡 **Conseil pour administrateur :** Connectez-vous pour accéder au panel d'administration.")
        else:
            st.info("💡 **Conseil :** Connectez-vous pour commencer à détecter des voitures !")
        
        # Bouton pour aller à la connexion (EN DEHORS DU FORM)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔐 Aller à la connexion", type="primary", use_container_width=True):
                from app.core.state_manager import StateManager
                StateManager.set("auth_tab", "login")
                # Réinitialiser l'état
                st.session_state.registration_success = False
                st.session_state.registered_user = None
                st.rerun()
        
        # Bouton pour créer un autre compte
        if st.button("➕ Créer un autre compte", type="secondary"):
            st.session_state.registration_success = False
            st.session_state.registered_user = None
            st.rerun()
        
        return  # Arrêter l'exécution ici pour afficher seulement le message de succès
    
    # Formulaire d'inscription
    with st.form("register_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Nom complet *")
            email = st.text_input("Email *")
        
        with col2:
            # Nouveau : Sélection du rôle
            role_options = {
                "user": "👤 Utilisateur - Accès aux fonctionnalités de base",
                "admin": "👑 Administrateur - Accès complet au système"
            }
            
            selected_role = st.selectbox(
                "Rôle *",
                options=["user", "admin"],
                format_func=lambda x: role_options[x],
                help="Choisissez le type de compte que vous souhaitez créer"
            )
            
            password = st.text_input("Mot de passe *", type="password")
            confirm = st.text_input("Confirmer mot de passe *", type="password")
        
        # Informations sur les rôles
        with st.expander("ℹ️ Information sur les rôles"):
            st.markdown("""
            **👤 Utilisateur (User):**
            - Accès aux fonctionnalités de détection de voitures
            - Historique personnel des détections
            - Chatbot d'assistance
            - Dashboard personnel
            
            **👑 Administrateur (Admin):**
            - Tous les droits utilisateur
            - Gestion des utilisateurs
            - Analytics système avancés
            - Configuration du système
            - Génération de rapports
            - Surveillance des logs
            """)
        
        submitted = st.form_submit_button("S'inscrire", type="primary")
        
        if submitted:
            # Validation
            errors = []
            
            if not full_name.strip():
                errors.append("Le nom complet est obligatoire.")
            
            if not email:
                errors.append("L'email est obligatoire.")
            elif not validate_email(email):
                errors.append("Email invalide.")
            
            if not password:
                errors.append("Le mot de passe est obligatoire.")
            elif len(password) < 6:
                errors.append("Le mot de passe doit contenir au moins 6 caractères.")
            elif password != confirm:
                errors.append("Les mots de passe ne correspondent pas.")
            
            if not selected_role:
                errors.append("Le rôle est obligatoire.")
            
            # Afficher les erreurs
            if errors:
                for error in errors:
                    st.error(error)
                return
            
            # Vérification email existant
            db = DatabaseManager()
            
            if db.email_exists(email):
                st.error("❌ Cet email est déjà utilisé !")
                return
            
            # Créer l'utilisateur avec rôle
            try:
                # Utiliser la nouvelle méthode
                user = db.create_user_with_role(full_name, email, password, selected_role)
                
                if user is None:
                    st.error("❌ Erreur serveur : impossible de créer le compte.")
                    return
                
                # Message de succès selon le rôle
                role_message = {
                    "user": "Votre compte utilisateur a été créé avec succès !",
                    "admin": "Votre compte administrateur a été créé avec succès !"
                }
                
                # Stocker les informations dans session_state
                st.session_state.registration_success = True
                st.session_state.registered_user = {
                    'message': role_message.get(selected_role, 'Compte créé avec succès !'),
                    'role': selected_role,
                    'email': email
                }
                
                # Recharger la page pour afficher le message de succès
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Erreur lors de la création du compte : {str(e)}")


if __name__ == "__main__":
    show_register()