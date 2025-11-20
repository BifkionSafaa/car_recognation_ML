"""
Car detection page
"""
import streamlit as st
import cv2
import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.predict import PredictionPipeline
from app.database import DatabaseManager
from src.logger import setup_logger

logger = setup_logger(__name__)

def show_detection():
    """Display detection page"""
    st.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='font-size: 2.5rem; background: linear-gradient(135deg, #667eea, #764ba2); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; color: #667eea;'>
            🔍 Détection de Voitures
        </h1>
        <p style='color: #4b5563; font-size: 1.1rem;'>
            Uploadez une image pour détecter et identifier les voitures avec l'IA
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize pipeline and database (silently, errors go to logs only)
    if "pipeline" not in st.session_state:
        try:
            st.session_state.pipeline = PredictionPipeline()
            logger.info("Pipeline ML initialise avec succes")
        except Exception as e:
            # Log detailed error for debugging
            import traceback
            logger.error(f"Erreur lors de l'initialisation du pipeline ML: {e}")
            logger.error(f"Traceback complet: {traceback.format_exc()}")
            st.session_state.pipeline = None
    
    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager()
    
    pipeline = st.session_state.pipeline
    db_manager = st.session_state.db_manager
    
    # File uploader with better styling
    st.markdown("### 📤 Uploader une image")
    uploaded_file = st.file_uploader(
        "Choisissez une image de voiture",
        type=["jpg", "jpeg", "png", "bmp"],
        help="Formats acceptés : JPG, JPEG, PNG, BMP"
    )
    
    # Process uploaded file
    if uploaded_file is not None:
        # Read image
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Display uploaded image
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class='card' style='padding: 20px;'>
                <h3 style='color: #667eea; margin-bottom: 15px;'>📷 Image Originale</h3>
            </div>
            """, unsafe_allow_html=True)
            st.image(image_rgb, use_container_width=True)
        
        # Run prediction (pipeline handles errors internally with fallback modes)
        if pipeline is None:
            # If pipeline couldn't be initialized, show a clear message
            with col2:
                st.markdown("""
                <div class='card' style='padding: 20px;'>
                    <h3 style='color: #667eea; margin-bottom: 15px;'>📊 Résultats</h3>
                </div>
                """, unsafe_allow_html=True)
                st.warning("⚠️ **Le système de détection n'est pas disponible**")
                st.info("""
                **Pourquoi ce message ?**
                - Le pipeline ML n'a pas pu être initialisé
                - Aucune détection ne peut être effectuée
                - **Aucune donnée ne sera enregistrée dans la base de données**
                
                **Solutions :**
                1. Vérifiez les logs pour plus de détails
                2. Rechargez la page (F5)
                3. Vérifiez que toutes les dépendances sont installées
                """)
        else:
            # Run prediction
            with st.spinner("Analyse de l'image en cours..."):
                result = pipeline.predict_from_array(image_rgb)
            
            if result["success"]:
                with col2:
                    st.markdown("""
                    <div class='card' style='padding: 20px;'>
                        <h3 style='color: #667eea; margin-bottom: 15px;'>✅ Résultats de Détection</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if result["num_cars"] > 0:
                        # Display result image
                        st.image(result["result_image"], use_container_width=True)
                        
                        st.markdown(f"""
                        <div style='text-align: center; padding: 15px; background: rgba(102, 126, 234, 0.1); border-radius: 10px; margin: 15px 0;'>
                            <h3 style='color: #667eea; margin: 0;'>
                                🚗 {result['num_cars']} voiture(s) détectée(s)
                            </h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display detection details
                        for i, detection in enumerate(result["detections"]):
                            classification = detection.get("classification", {})
                            
                            st.markdown(f"""
                            <div class='card' style='margin: 20px 0; padding: 25px;'>
                                <h3 style='color: #667eea; margin-bottom: 20px;'>
                                    🚗 Voiture {i + 1}
                                </h3>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Check if classification is available
                            brand = classification.get("brand", "Unknown")
                            model = classification.get("model", "Unknown")
                            note = classification.get("note", "")
                            
                            # Show warning if classification is not available
                            if brand == "Non disponible" or "Non disponible" in brand or note:
                                st.info("ℹ️ **Note:** La détection YOLO fonctionne (voitures détectées), mais la classification de marque/modèle nécessite un modèle CNN entraîné. Actuellement, seule la détection est active.")
                            
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("🏷️ Marque", brand)
                            with col2:
                                st.metric("🚙 Modèle", model)
                            with col3:
                                confidence = classification.get("confidence", 0)
                                if confidence > 0:
                                    st.metric("📊 Confiance", f"{confidence:.0%}")
                                else:
                                    st.metric("📊 Confiance", "N/A")
                            
                            # Save to database (only if we have valid classification)
                            if i == 0 and brand != "Non disponible" and "Non disponible" not in brand:
                                db_manager.insert_detection(
                                    uploaded_file.name,
                                    brand,
                                    model,
                                    float(classification.get("confidence", 0))
                                )
                    else:
                        st.warning("No cars detected in the image. Please try another image.")
            else:
                with col2:
                    st.error(f"Error: {result.get('error', 'Unknown error')}")
