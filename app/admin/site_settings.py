"""
Paramètres du site - Configuration générale (Version corrigée)
"""
import streamlit as st
from app.config_manager import config_manager

def show_site_settings():
    """Interface de configuration du site"""
    
    st.title("⚙️ PARAMÈTRES DU SITE")
    st.markdown("---")
    
    # Charger les valeurs actuelles depuis la configuration
    try:
        current_settings = {
            'enable_chatbot': config_manager.get('enable_chatbot', True),
            'enable_detection': config_manager.get('enable_detection', True),
            'enable_history': config_manager.get('enable_history', True),
            'enable_registration': config_manager.get('enable_registration', True),
            'enable_email_verification': config_manager.get('enable_email_verification', False),
            'enable_two_factor': config_manager.get('enable_two_factor', False),
            'max_detections_per_day': config_manager.get('max_detections_per_day', 50),
            'max_chat_messages_per_day': config_manager.get('max_chat_messages_per_day', 100),
            'max_file_size_mb': config_manager.get('max_file_size_mb', 10),
            'session_timeout_minutes': config_manager.get('session_timeout_minutes', 60),
            'min_password_length': config_manager.get('min_password_length', 8),
            'require_special_chars': config_manager.get('require_special_chars', True),
            'max_login_attempts': config_manager.get('max_login_attempts', 5),
            'lockout_duration_minutes': config_manager.get('lockout_duration_minutes', 30),
            'site_name': config_manager.get('site_name', 'Car Recognition AI'),
            'default_language': config_manager.get('default_language', 'Français'),
            'contact_email': config_manager.get('contact_email', 'contact@carrecognition.com'),
            'support_email': config_manager.get('support_email', 'support@carrecognition.com'),
            'timezone': config_manager.get('timezone', 'Europe/Paris')
        }
    except Exception as e:
        st.error(f"Erreur chargement paramètres: {e}")
        current_settings = config_manager._get_default_settings()
    
    # Onglets
    tab1, tab2, tab3, tab4 = st.tabs(["🏠 Général", "🔧 Fonctionnalités", "📊 Limites", "🛡️ Sécurité"])
    
    with tab1:
        st.subheader("Configuration générale")
        
        with st.form("general_settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                site_name = st.text_input("Nom du site", value=current_settings['site_name'])
                default_language = st.selectbox(
                    "Langue par défaut",
                    ["Français", "Anglais", "Espagnol", "Allemand", "Arabe"],
                    index=["Français", "Anglais", "Espagnol", "Allemand", "Arabe"].index(current_settings['default_language']) 
                    if current_settings['default_language'] in ["Français", "Anglais", "Espagnol", "Allemand", "Arabe"] else 0
                )
                
                logo_file = st.file_uploader("Logo du site", type=['png', 'jpg', 'svg'])
                if logo_file is not None:
                    st.image(logo_file, caption="Nouveau logo", width=100)
            
            with col2:
                contact_email = st.text_input("Email de contact", value=current_settings['contact_email'])
                support_email = st.text_input("Email support", value=current_settings['support_email'])
                
                timezone = st.selectbox(
                    "Fuseau horaire",
                    ["Europe/Paris", "UTC", "America/New_York", "Asia/Tokyo"],
                    index=["Europe/Paris", "UTC", "America/New_York", "Asia/Tokyo"].index(current_settings['timezone']) 
                    if current_settings['timezone'] in ["Europe/Paris", "UTC", "America/New_York", "Asia/Tokyo"] else 0
                )
            
            if st.form_submit_button("💾 Sauvegarder les paramètres", type="primary"):
                # Sauvegarder dans la base
                config_manager.set('site_name', site_name)
                config_manager.set('default_language', default_language)
                config_manager.set('contact_email', contact_email)
                config_manager.set('support_email', support_email)
                config_manager.set('timezone', timezone)
                
                st.success("✅ Paramètres généraux sauvegardés")
                st.rerun()
    
    with tab2:
        st.subheader("Activation des fonctionnalités")
        
        with st.form("features_settings"):
            st.markdown("### 🎯 Fonctionnalités principales")
            
            col1, col2 = st.columns(2)
            
            with col1:
                enable_chatbot = st.checkbox("Activer le chatbot", value=current_settings['enable_chatbot'])
                enable_detection = st.checkbox("Activer la détection d'images", value=current_settings['enable_detection'])
                enable_history = st.checkbox("Activer l'historique", value=current_settings['enable_history'])
            
            with col2:
                enable_registration = st.checkbox("Autoriser les inscriptions", value=current_settings['enable_registration'])
                enable_email_verification = st.checkbox("Vérification email", value=current_settings['enable_email_verification'])
                enable_two_factor = st.checkbox("Authentification à 2 facteurs", value=current_settings['enable_two_factor'])
            
            st.markdown("### 🔔 Notifications")
            
            email_notifications = st.checkbox("Notifications par email", value=True)
            if email_notifications:
                col1, col2 = st.columns(2)
                with col1:
                    notify_new_user = st.checkbox("Nouvel utilisateur", value=True)
                    notify_error = st.checkbox("Erreurs système", value=True)
                with col2:
                    notify_detection = st.checkbox("Nouvelle détection", value=False)
                    notify_chat = st.checkbox("Nouvelle conversation", value=False)
            
            if st.form_submit_button("💾 Sauvegarder les fonctionnalités", type="primary"):
                # Sauvegarder dans la base
                config_manager.set('enable_chatbot', enable_chatbot)
                config_manager.set('enable_detection', enable_detection)
                config_manager.set('enable_history', enable_history)
                config_manager.set('enable_registration', enable_registration)
                config_manager.set('enable_email_verification', enable_email_verification)
                config_manager.set('enable_two_factor', enable_two_factor)
                
                st.success("✅ Fonctionnalités sauvegardées")
                st.rerun()
    
    with tab3:
        st.subheader("Limites d'utilisation")
        
        with st.form("limits_settings"):
            st.markdown("### 📊 Limites quotidiennes")
            
            col1, col2 = st.columns(2)
            
            with col1:
                max_detections_per_day = st.number_input(
                    "Détections max par jour",
                    min_value=1,
                    max_value=1000,
                    value=current_settings['max_detections_per_day'],
                    help="Nombre maximum de détections par utilisateur par jour"
                )
                
                max_chat_messages_per_day = st.number_input(
                    "Messages chatbot max par jour",
                    min_value=1,
                    max_value=500,
                    value=current_settings['max_chat_messages_per_day'],
                    help="Nombre maximum de messages chatbot par utilisateur par jour"
                )
            
            with col2:
                max_file_size_mb = st.number_input(
                    "Taille max fichier (MB)",
                    min_value=1,
                    max_value=100,
                    value=current_settings['max_file_size_mb'],
                    help="Taille maximale des images uploadées"
                )
                
                session_timeout_minutes = st.number_input(
                    "Timeout session (minutes)",
                    min_value=5,
                    max_value=480,
                    value=current_settings['session_timeout_minutes'],
                    help="Durée d'inactivité avant déconnexion"
                )
            
            if st.form_submit_button("💾 Sauvegarder les limites", type="primary"):
                # Sauvegarder dans la base
                config_manager.set('max_detections_per_day', max_detections_per_day)
                config_manager.set('max_chat_messages_per_day', max_chat_messages_per_day)
                config_manager.set('max_file_size_mb', max_file_size_mb)
                config_manager.set('session_timeout_minutes', session_timeout_minutes)
                
                st.success("✅ Limites sauvegardées")
                st.rerun()
    
    with tab4:
        st.subheader("Paramètres de sécurité")
        
        with st.form("security_settings"):
            st.markdown("### 🔐 Authentification")
            
            min_password_length = st.slider(
                "Longueur min mot de passe",
                min_value=6,
                max_value=20,
                value=current_settings['min_password_length']
            )
            
            require_special_chars = st.checkbox(
                "Caractères spéciaux requis",
                value=current_settings['require_special_chars']
            )
            
            max_login_attempts = st.number_input(
                "Tentatives de connexion max",
                min_value=1,
                max_value=10,
                value=current_settings['max_login_attempts']
            )
            
            lockout_duration_minutes = st.number_input(
                "Durée de blocage (minutes)",
                min_value=1,
                max_value=1440,
                value=current_settings['lockout_duration_minutes']
            )
            
            st.markdown("### 🛡️ Protection")
            
            enable_ip_whitelist = st.checkbox("Liste blanche IP", value=False)
            if enable_ip_whitelist:
                allowed_ips = st.text_area(
                    "IPs autorisées (une par ligne)",
                    value="127.0.0.1\n192.168.1.0/24"
                )
            
            enable_brute_force_protection = st.checkbox(
                "Protection brute force",
                value=True
            )
            
            if st.form_submit_button("💾 Sauvegarder la sécurité", type="primary"):
                # Sauvegarder dans la base
                config_manager.set('min_password_length', min_password_length)
                config_manager.set('require_special_chars', require_special_chars)
                config_manager.set('max_login_attempts', max_login_attempts)
                config_manager.set('lockout_duration_minutes', lockout_duration_minutes)
                
                st.success("✅ Paramètres de sécurité sauvegardés")
                st.rerun()
    
    # Boutons d'action
   

if __name__ == "__main__":
    show_site_settings()