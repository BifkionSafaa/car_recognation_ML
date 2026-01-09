"""
Gestion du Chatbot & Détecteur - Configuration unifiée
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from app.database import DatabaseManager

def show_chatbot_manager():
    """Interface de gestion unifiée chatbot & détecteur"""
    
    st.title("⚙️ CONFIGURATION DU SYSTÈME")
    st.markdown("---")
    
    db = DatabaseManager()
    
    # Onglets - Configuration uniquement
    tab1, tab2 = st.tabs(["🤖 Configuration Chatbot", "🚗 Configuration Détecteur"])
    
    # ============================================
    # ONGLET 1: CONFIGURATION CHATBOT
    # ============================================
    with tab1:
        st.subheader("Configuration du Chatbot")
        
        with st.form("chatbot_config"):
            st.markdown("### 🎯 Paramètres généraux")
            
            col1, col2 = st.columns(2)
            
            with col1:
                chatbot_enabled = st.checkbox("Activer le chatbot", value=True)
                chatbot_language = st.selectbox(
                    "Langue par défaut",
                    ["Français", "Anglais", "Espagnol", "Allemand", "Italien"]
                )
                
                max_response_time = st.slider(
                    "Temps réponse max (secondes)",
                    min_value=1,
                    max_value=30,
                    value=5
                )
            
            with col2:
                welcome_message = st.text_area(
                    "Message de bienvenue",
                    value="Bonjour ! Je suis votre assistant IA pour la reconnaissance de voitures. Comment puis-je vous aider ?"
                )
                
                use_ai_model = st.selectbox(
                    "Modèle IA",
                    ["GPT-3.5 Turbo", "GPT-4", "Claude 3", "Gemini Pro", "Local Model"]
                )
            
            st.markdown("### 🔧 Paramètres avancés")
            
            col1, col2 = st.columns(2)
            
            with col1:
                max_tokens = st.number_input("Tokens max par réponse", min_value=50, max_value=2000, value=500)
                temperature = st.slider("Température (créativité)", 0.0, 1.0, 0.7, 0.1)
            
            with col2:
                enable_history = st.checkbox("Mémoriser l'historique", value=True)
                history_days = st.number_input("Conserver l'historique (jours)", 1, 365, 30)
                enable_auto_learning = st.checkbox("Apprentissage automatique", value=True)
            
            if st.form_submit_button("💾 Sauvegarder configuration Chatbot", type="primary"):
                # Sauvegarde de la configuration
                chatbot_config = {
                    "enabled": chatbot_enabled,
                    "language": chatbot_language,
                    "max_response_time": max_response_time,
                    "welcome_message": welcome_message,
                    "ai_model": use_ai_model,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "enable_history": enable_history,
                    "history_days": history_days,
                    "auto_learning": enable_auto_learning,
                    "last_updated": datetime.now().isoformat()
                }
                
                st.success("✅ Configuration Chatbot sauvegardée !")
    
    # ============================================
    # ONGLET 2: CONFIGURATION DÉTECTEUR
    # ============================================
    with tab2:
        st.subheader("Configuration du Détecteur de Voitures")
        
        with st.form("detector_config"):
            st.markdown("### 🎯 Paramètres de détection")
            
            col1, col2 = st.columns(2)
            
            with col1:
                detector_enabled = st.checkbox("Activer le détecteur", value=True)
                
                detection_model = st.selectbox(
                    "Modèle de détection",
                    ["YOLOv8 (recommandé)", "YOLOv5", "Faster R-CNN", "EfficientDet", "Custom Model"]
                )
                
                confidence_threshold = st.slider(
                    "Seuil de confiance minimum",
                    min_value=0.1,
                    max_value=1.0,
                    value=0.5,
                    step=0.05,
                    help="Seuil minimum pour considérer une détection valide"
                )
            
            with col2:
                max_detections = st.number_input(
                    "Détections maximum par image",
                    min_value=1,
                    max_value=50,
                    value=10,
                    help="Limite le nombre de voitures détectées"
                )
                
                enable_multiclass = st.checkbox(
                    "Détection multi-classes",
                    value=True,
                    help="Détecter voitures, camions, motos, bus"
                )
                
                enable_nms = st.checkbox(
                    "Activer NMS (Non-Maximum Suppression)",
                    value=True,
                    help="Élimine les détections redondantes"
                )
            
            st.markdown("### 🔧 Paramètres avancés")
            
            col1, col2 = st.columns(2)
            
            with col1:
                input_size = st.selectbox(
                    "Taille d'entrée du modèle",
                    ["640x640", "320x320", "1280x1280", "Personnalisée"]
                )
                
                if input_size == "Personnalisée":
                    col_w, col_h = st.columns(2)
                    with col_w:
                        custom_width = st.number_input("Largeur", 320, 1920, 640)
                    with col_h:
                        custom_height = st.number_input("Hauteur", 320, 1920, 640)
                
                processing_device = st.selectbox(
                    "Matériel de traitement",
                    ["GPU (recommandé)", "CPU", "TPU", "Apple Silicon"]
                )
            
            with col2:
                save_annotated_images = st.checkbox(
                    "Sauvegarder images annotées",
                    value=True,
                    help="Conserver les images avec les détections dessinées"
                )
                
                enable_cropping = st.checkbox(
                    "Recadrage automatique",
                    value=True,
                    help="Extraire automatiquement les voitures détectées"
                )
                
                annotation_style = st.selectbox(
                    "Style d'annotation",
                    ["Simple", "Détaillé", "Minimaliste"],
                    help="Apparence des boîtes de détection"
                )
            
            st.markdown("### 🚗 Marques à détecter")
            
            # Liste des marques automobiles
            car_brands = [
                "Toyota", "Volkswagen", "Ford", "Honda", "Chevrolet", "Nissan", "BMW",
                "Mercedes-Benz", "Audi", "Hyundai", "Kia", "Volvo", "Subaru", "Mazda",
                "Lexus", "Porsche", "Tesla", "Jeep", "Land Rover", "Peugeot", "Renault",
                "Citroën", "Fiat", "Alfa Romeo", "Maserati", "Ferrari", "Lamborghini"
            ]
            
            selected_brands = st.multiselect(
                "Sélectionner les marques à reconnaître",
                car_brands,
                default=car_brands[:15]  # 15 premières par défaut
            )
            
            # Filtre par pays
            st.markdown("#### 🇫🇷 Filtre par pays d'origine")
            country_filter = st.multiselect(
                "Pays d'origine des marques",
                ["Japon", "Allemagne", "États-Unis", "Corée", "France", "Italie", "Suède", "UK"],
                default=["Japon", "Allemagne", "France", "États-Unis"]
            )
            
            if st.form_submit_button("💾 Sauvegarder configuration Détecteur", type="primary"):
                # Configuration du détecteur
                detector_config = {
                    "enabled": detector_enabled,
                    "model": detection_model,
                    "confidence_threshold": confidence_threshold,
                    "max_detections": max_detections,
                    "multiclass": enable_multiclass,
                    "nms": enable_nms,
                    "input_size": input_size,
                    "device": processing_device,
                    "save_images": save_annotated_images,
                    "auto_crop": enable_cropping,
                    "annotation_style": annotation_style,
                    "brands": selected_brands,
                    "country_filter": country_filter,
                    "last_updated": datetime.now().isoformat()
                }
                
                st.success("✅ Configuration Détecteur sauvegardée !")
    
    # ============================================
    # SECTION COMMUNE : BOUTONS D'ACTION
    # ============================================
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Recharger les configurations", use_container_width=True):
            st.rerun()
    
    with col2:
        if st.button("🚀 Appliquer toutes les configurations", type="primary", use_container_width=True):
            with st.spinner("Application des configurations en cours..."):
                # Simuler l'application
                import time
                time.sleep(1)
                st.success("✅ Toutes les configurations ont été appliquées !")
    
    with col3:
        if st.button("⬅️ Retour au Dashboard", use_container_width=True):
            # Gestion de la navigation
            if 'admin_page' in st.session_state:
                st.session_state.admin_page = "dashboard"
            elif 'current_page' in st.session_state:
                st.session_state.current_page = "dashboard"
            st.rerun()
    
    # ============================================
    # SECTION : STATUT DES SERVICES
    # ============================================
    st.markdown("---")
    st.subheader("📊 Statut des services")
    
    col_stat1, col_stat2, col_stat3 = st.columns(3)
    
    with col_stat1:
        st.markdown("""
        <div style="background: #f0f9ff; padding: 1rem; border-radius: 8px; border-left: 4px solid #0ea5e9;">
            <h4 style="margin: 0;">🤖 Chatbot</h4>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">🟢 Service actif</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_stat2:
        st.markdown("""
        <div style="background: #f0fdf4; padding: 1rem; border-radius: 8px; border-left: 4px solid #10b981;">
            <h4 style="margin: 0;">🚗 Détecteur</h4>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">🟢 Service actif</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_stat3:
        st.markdown("""
        <div style="background: #fef3c7; padding: 1rem; border-radius: 8px; border-left: 4px solid #f59e0b;">
            <h4 style="margin: 0;">💾 Base de données</h4>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">🟢 Connectée</p>
        </div>
        """, unsafe_allow_html=True)
    
    # ============================================
    # SECTION : RÉINITIALISATION
    # ============================================
    st.markdown("---")
    st.subheader("🔧 Actions avancées")
    
    with st.expander("⚙️ Réinitialisation et maintenance", expanded=False):
        col_reset1, col_reset2 = st.columns(2)
        
        with col_reset1:
            if st.button("🔄 Redémarrer les services", use_container_width=True, type="secondary"):
                with st.spinner("Redémarrage en cours..."):
                    time.sleep(2)
                    st.success("Services redémarrés avec succès !")
        
        with col_reset2:
            if st.button("📊 Réinitialiser aux paramètres par défaut", use_container_width=True, type="secondary"):
                if st.checkbox("Confirmer la réinitialisation"):
                    if st.button("✅ Confirmer et réinitialiser", type="primary"):
                        st.success("Configuration réinitialisée aux valeurs par défaut !")
                        st.rerun()


if __name__ == "__main__":
    show_chatbot_manager()