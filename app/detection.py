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
            # Try new architecture first
            st.session_state.pipeline = PredictionPipeline(use_new_architecture=True)
            logger.info("Pipeline ML initialise avec succes (nouvelle architecture)")
            st.session_state.pipeline_error = None
        except Exception as e:
            # Log detailed error for debugging
            import traceback
            error_traceback = traceback.format_exc()
            logger.error(f"Erreur lors de l'initialisation du pipeline ML (nouvelle architecture): {e}")
            logger.error(f"Traceback complet: {error_traceback}")
            
            # Try legacy architecture as fallback
            try:
                logger.info("Tentative avec l'architecture legacy...")
                st.session_state.pipeline = PredictionPipeline(use_new_architecture=False)
                logger.info("Pipeline ML initialise avec succes (architecture legacy)")
                st.session_state.pipeline_error = None
            except Exception as e2:
                logger.error(f"Erreur lors de l'initialisation du pipeline ML (architecture legacy): {e2}")
                logger.error(f"Traceback complet: {traceback.format_exc()}")
                st.session_state.pipeline = None
                st.session_state.pipeline_error = str(e2)
                st.session_state.pipeline_error_trace = traceback.format_exc()
                # Also log to console for debugging
                logger.error(f"Pipeline initialization failed. Error: {e2}")
                logger.error(f"Full traceback: {st.session_state.pipeline_error_trace}")
    
    # Initialize database manager using StateManager (handles errors gracefully)
    try:
        from app.core.state_manager import StateManager
        db_manager = StateManager.get_db_manager()
    except Exception as e:
        logger.error(f"Erreur lors de l'initialisation de DatabaseManager: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        db_manager = None
    
    pipeline = st.session_state.pipeline
    
    # Show warning if pipeline is not initialized
    if pipeline is None:
        st.error("⚠️ **Le système de détection n'est pas disponible**")
        
        # Show error if it was stored
        if st.session_state.get("pipeline_error"):
            st.error(f"**Erreur détectée:** {st.session_state.pipeline_error}")
        
        with st.expander("🔍 Diagnostic et Solutions", expanded=True):
            st.markdown("**État actuel du système :**")
            
            # Check components
            col_check1, col_check2, col_check3 = st.columns(3)
            
            with col_check1:
                try:
                    import tensorflow as tf
                    st.success("✅ TensorFlow installé")
                except ImportError:
                    st.error("❌ TensorFlow non installé")
            
            with col_check2:
                from pathlib import Path
                if Path("models/car_cnn.h5").exists():
                    st.success("✅ Modèle CNN trouvé")
                else:
                    st.error("❌ Modèle CNN introuvable")
            
            with col_check3:
                try:
                    from ultralytics import YOLO
                    st.success("✅ YOLO disponible")
                except ImportError:
                    st.error("❌ YOLO non installé")
            
            # Show stored error if exists
            if st.session_state.get("pipeline_error"):
                st.markdown("---")
                st.error(f"**❌ Erreur détectée:** {st.session_state.pipeline_error}")
                if st.session_state.get("pipeline_error_trace"):
                    with st.expander("📋 Traceback complet (cliquez pour voir les détails)", expanded=True):
                        st.code(st.session_state.pipeline_error_trace, language="python")
            
            # Try to initialize pipeline again
            st.markdown("---")
            st.markdown("**🔄 Réinitialisation du pipeline**")
            if st.button("🔄 Réessayer l'initialisation du pipeline", type="primary", use_container_width=True):
                try:
                    with st.spinner("⏳ Initialisation en cours... Cela peut prendre quelques secondes..."):
                        # Test initialization
                        test_pipeline = PredictionPipeline(use_new_architecture=False)
                        # If successful, store it
                        st.session_state.pipeline = test_pipeline
                        st.session_state.pipeline_error = None
                        st.session_state.pipeline_error_trace = None
                    st.success("✅ Pipeline initialisé avec succès!")
                    st.balloons()
                    st.info("🔄 Rechargement de la page...")
                    st.rerun()
                except Exception as e:
                    import traceback
                    error_trace = traceback.format_exc()
                    st.error(f"❌ Erreur lors de l'initialisation: {str(e)}")
                    with st.expander("📋 Détails techniques de l'erreur (cliquez pour voir)", expanded=True):
                        st.code(error_trace, language="python")
                    # Store error for display
                    st.session_state.pipeline_error = str(e)
                    st.session_state.pipeline_error_trace = error_trace
            
            # Test initialization directly
            st.markdown("---")
            st.markdown("**🧪 Test d'initialisation directe**")
            if st.button("🧪 Tester l'initialisation maintenant", use_container_width=True):
                try:
                    with st.spinner("Test en cours..."):
                        test_pipeline = PredictionPipeline(use_new_architecture=False)
                    st.success("✅ Test réussi! Le pipeline peut s'initialiser.")
                    st.info("💡 Cliquez sur '🔄 Réessayer' ci-dessus pour l'initialiser dans l'application.")
                except Exception as e:
                    import traceback
                    st.error(f"❌ Test échoué: {str(e)}")
                    with st.expander("📋 Détails de l'erreur", expanded=True):
                        st.code(traceback.format_exc(), language="python")
            
            st.markdown("""
            **Solutions possibles :**
            1. **Installez les dépendances manquantes :**
               ```bash
               pip install tensorflow ultralytics scipy
               ```
            2. **Vérifiez que le modèle existe :**
               - `models/car_cnn.h5` doit exister (173 MB)
            3. **Rechargez la page (F5)**
            4. **Vérifiez les logs** dans le terminal où Streamlit tourne
            5. **Redémarrez Streamlit** complètement
            """)
        st.markdown("---")
    
    # File uploader with better styling
    st.markdown("### 📤 Uploader une image")
    uploaded_file = st.file_uploader(
        "Choisissez une image de voiture",
        type=["jpg", "jpeg", "png", "bmp"],
        help="Formats acceptés : JPG, JPEG, PNG, BMP"
    )
    
    # Process uploaded file
    if uploaded_file is not None:
        # Show progress indicator
        progress_bar = st.progress(0)
        status_text = st.empty()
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
                st.error("⚠️ **Le système de détection n'est pas disponible**")
                st.info("""
                **Note importante :**
                - Aucune détection ne peut être effectuée actuellement
                - **Aucune donnée ne sera enregistrée dans la base de données**
                - Utilisez le diagnostic ci-dessus pour résoudre le problème
                """)
        else:
            # Run prediction with progress indicators
            # Step 1: YOLO Detection
            status_text.info("🔍 **Étape 1/3:** Détection des voitures avec YOLO...")
            progress_bar.progress(33)
            
            # Note: predict_from_array doesn't support incremental progress
            # We'll show progress after completion
            result = pipeline.predict_from_array(image_rgb)
            
            # Step 2: Classification
            if result.get("success") and result.get("num_cars", 0) > 0:
                status_text.info("🧠 **Étape 2/3:** Classification des voitures avec CNN...")
                progress_bar.progress(66)
            
            # Step 3: Finalization
            status_text.info("✨ **Étape 3/3:** Finalisation des résultats...")
            progress_bar.progress(100)
            
            # Clear progress indicators
            status_text.empty()
            progress_bar.empty()
            
            if result.get("success"):
                with col2:
                    st.markdown("""
                    <div class='card' style='padding: 20px;'>
                        <h3 style='color: #667eea; margin-bottom: 15px;'>✅ Résultats de Détection</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    num_cars = result.get("num_cars", 0)
                    
                    if num_cars > 0:
                        # Display result image
                        st.image(result["result_image"], use_container_width=True)
                        
                        st.markdown(f"""
                        <div style='text-align: center; padding: 15px; background: rgba(102, 126, 234, 0.1); border-radius: 10px; margin: 15px 0;'>
                            <h3 style='color: #667eea; margin: 0;'>
                                🚗 {num_cars} voiture(s) détectée(s)
                            </h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display detection details with improved visualization
                        for i, detection in enumerate(result["detections"]):
                            classification = detection.get("classification", {})
                            yolo_confidence = detection.get("confidence", 0)
                            
                            # Color scheme for each car
                            colors = ["#667eea", "#48bb78", "#ed8936", "#9f7aea", "#38b2ac", "#f56565"]
                            car_color = colors[i % len(colors)]
                            
                            st.markdown(f"""
                            <div class='card' style='margin: 20px 0; padding: 25px; border-left: 5px solid {car_color};'>
                                <h3 style='color: {car_color}; margin-bottom: 20px;'>
                                    🚗 Voiture {i + 1}
                                </h3>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Check if classification is available
                            brand = classification.get("brand", "Unknown")
                            model = classification.get("model", "Unknown")
                            class_name = classification.get("class_name", "")
                            note = classification.get("note", "")
                            cnn_confidence = classification.get("confidence", 0)
                            top_5 = classification.get("top_5", [])
                            
                            # Get enrichment data (from car_specs.json, Wikipedia)
                            enrichment = classification.get("enrichment", {})
                            suggestions = classification.get("suggestions", [])
                            
                            # Show warning if classification is not available
                            if brand == "Non disponible" or "Non disponible" in brand or note:
                                if "Non disponible" in brand or "Non disponible" in model:
                                    st.info("ℹ️ **Note:** La détection YOLO fonctionne (voitures détectées), mais la classification de marque/modèle nécessite un modèle CNN entraîné. Actuellement, seule la détection est active.")
                                elif note:
                                    st.warning(f"⚠️ **Note:** {note}")
                            
                            # Show enrichment suggestions if available
                            if suggestions:
                                st.warning(f"""
                                💡 **💡 Suggestions de marques alternatives (basées sur Wikipedia et notre base de connaissances) :**
                                
                                Le modèle CNN a prédit **'{brand}'**, mais notre système a trouvé des marques similaires dans la base de connaissances :
                                
                                **Marques suggérées :** {', '.join(suggestions[:5])}
                                
                                ℹ️ **Pourquoi ces suggestions ?**
                                - Le modèle CNN est limité aux 196 classes de Stanford Cars
                                - Notre système utilise **Wikipedia** et **car_specs.json** pour enrichir les résultats
                                - Si vous savez que votre voiture est une **Opel**, ces suggestions peuvent vous aider
                                
                                ⚠️ **Note importante :** Si votre voiture est une Opel, le modèle ne peut pas la reconnaître directement car Opel n'est pas dans Stanford Cars. 
                                Le système suggère Opel car il a trouvé que "Metro" pourrait être un modèle d'Opel dans notre base de connaissances.
                                """)
                            
                            # Show enrichment info
                            if enrichment.get("note"):
                                if "n'est pas dans le dataset" in enrichment["note"] or "Confiance faible" in enrichment["note"]:
                                    st.warning(enrichment["note"])
                                else:
                                    st.info(enrichment["note"])
                            
                            # Always show alternative brands if available (even if not in suggestions)
                            alternative_brands = enrichment.get("alternative_brands", [])
                            if alternative_brands and not suggestions:
                                st.info(f"""
                                💡 **Marques alternatives trouvées :** {', '.join(alternative_brands[:3])}
                                """)
                            
                            # Show info about dataset limitations
                            st.info("""
                            ℹ️ **Information importante :**
                            - Le modèle CNN a été entraîné sur le dataset **Stanford Cars** (196 classes)
                            - Le système utilise **Wikipedia** et **car_specs.json** pour enrichir les résultats
                            - Si votre voiture n'est pas dans Stanford Cars, le système suggère des alternatives depuis la base de connaissances
                            - Vérifiez le **Top 5 prédictions** ci-dessous pour voir les autres possibilités
                            """)
                            
                            # Display full class name for clarity
                            if class_name:
                                with st.expander("ℹ️ Informations complètes", expanded=False):
                                    st.info(f"**Nom complet de la classe:** {class_name}")
                                    st.caption("💡 Le dataset Stanford Cars utilise des noms de classes au format 'Marque Modèle Type Année' ou 'Année Marque Modèle Type'")
                                    st.warning("""
                                    ⚠️ **Limitation importante :**
                                    - Le modèle CNN a été entraîné sur le dataset **Stanford Cars** (196 classes)
                                    - Si votre voiture n'est pas dans ce dataset, le modèle ne pourra pas la reconnaître correctement
                                    - Le modèle peut faire des erreurs, surtout si la voiture ressemble à une autre du dataset
                                    - **Opel n'est pas dans le dataset Stanford Cars**, donc le modèle ne peut pas reconnaître les Opel
                                    - Vérifiez le **Top 5 prédictions** ci-dessous pour voir les autres possibilités
                                    """)
                            
                            # Main metrics row
                            col1, col2, col3, col4 = st.columns(4)
                            
                            with col1:
                                st.metric("🏷️ Marque", brand)
                                st.caption("Marque du véhicule")
                            with col2:
                                st.metric("🚙 Modèle", model)
                                st.caption("Modèle et type du véhicule")
                            with col3:
                                if cnn_confidence > 0:
                                    # Visual confidence indicator
                                    confidence_pct = cnn_confidence * 100
                                    color = "🟢" if confidence_pct >= 70 else "🟡" if confidence_pct >= 40 else "🔴"
                                    st.metric("📊 Confiance CNN", f"{color} {confidence_pct:.1f}%")
                                    
                                    # Progress bar for confidence
                                    st.progress(cnn_confidence)
                                else:
                                    st.metric("📊 Confiance CNN", "N/A")
                            with col4:
                                st.metric("🎯 Confiance YOLO", f"{yolo_confidence:.0%}")
                                st.progress(yolo_confidence)
                            
                            # Top-5 predictions if available
                            if top_5 and len(top_5) > 0:
                                st.markdown("#### 🔝 Top 5 Prédictions")
                                with st.expander("ℹ️ Pourquoi afficher les Top-5 ?", expanded=False):
                                    st.markdown("""
                                    Le modèle CNN calcule une probabilité pour **chaque** classe (196 au total). 
                                    Les Top-5 montrent les **5 classes les plus probables** selon le modèle.
                                    
                                    **Utilité :**
                                    - 📊 Voir le niveau de confiance du modèle
                                    - 🔄 Consulter les alternatives si la 1ère prédiction semble incorrecte
                                    - 👁️ Comprendre si le modèle hésite entre plusieurs options similaires
                                    
                                    *Exemple : Si la 1ère prédiction a 6.8% et la 2ème a 5.2%, le modèle hésite.*
                                    """)
                                st.caption("Les 5 classes les plus probables selon le modèle CNN")
                                for rank, pred in enumerate(top_5, 1):
                                    pred_name = pred.get("class_name", f"Class {pred.get('class_id', '?')}")
                                    pred_conf = pred.get("confidence", 0)
                                    
                                    # Parse class name using utility function (same as CNNClassifier)
                                    from src.class_name_parser import parse_class_name
                                    parsed = parse_class_name(pred_name)
                                    pred_brand = parsed["brand"]
                                    pred_model = parsed["model"]
                                    
                                    # Visual indicator
                                    badge = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
                                    
                                    col_pred1, col_pred2, col_pred3 = st.columns([1, 3, 2])
                                    with col_pred1:
                                        st.markdown(f"**{badge}**")
                                    with col_pred2:
                                        st.markdown(f"**{pred_brand} {pred_model}**")
                                        st.caption(f"*{pred_name}*")
                                    with col_pred3:
                                        st.progress(pred_conf)
                                        st.caption(f"{pred_conf*100:.1f}%")
                            
                            # Save to database (only if we have valid classification)
                            if i == 0 and brand != "Non disponible" and "Non disponible" not in brand:
                                if db_manager is not None:
                                    try:
                                        # Get image dimensions from result
                                        image_shape = result.get("image_shape", ())
                                        image_height = image_shape[0] if len(image_shape) > 0 else None
                                        image_width = image_shape[1] if len(image_shape) > 1 else None
                                        
                                        # Get processing time
                                        processing_time = result.get("processing_time", None)
                                        
                                        # Get image size from uploaded file
                                        image_size = uploaded_file.size if hasattr(uploaded_file, 'size') else None
                                        
                                        # Generate processed filename (same as original for now)
                                        processed_filename = uploaded_file.name
                                        
                                        # Get bounding box from detection
                                        bbox = detection.get("box", None)
                                        
                                        # Try to get IP address and user agent (Streamlit doesn't expose these easily)
                                        # These will be None if not available
                                        ip_address = None
                                        user_agent = None
                                        try:
                                            # Streamlit doesn't directly expose request headers
                                            # These fields will remain NULL for now
                                            pass
                                        except:
                                            pass
                                        
                                        # Insert main detection record
                                        detection_id = db_manager.insert_detection(
                                    uploaded_file.name,
                                    brand,
                                    model,
                                            float(cnn_confidence),
                                            user_id=None,  # No user authentication yet
                                            processing_time=processing_time,
                                            image_width=image_width,
                                            image_height=image_height,
                                            image_size=image_size,
                                            processed_filename=processed_filename,
                                            ip_address=ip_address,
                                            user_agent=user_agent
                                        )
                                        
                                        # Insert detection details with bounding box if available
                                        if detection_id > 0 and bbox:
                                            try:
                                                # Prepare top-5 predictions for JSON storage
                                                all_predictions = None
                                                if top_5 and len(top_5) > 0:
                                                    all_predictions = {
                                                        "top_5": [
                                                            {
                                                                "class_id": p.get("class_id"),
                                                                "class_name": p.get("class_name"),
                                                                "confidence": p.get("confidence")
                                                            }
                                                            for p in top_5
                                                        ]
                                                    }
                                                
                                                db_manager.insert_detection_detail(
                                                    detection_id=detection_id,
                                                    bbox=bbox,
                                                    bbox_confidence=yolo_confidence,
                                                    predicted_brand=brand,
                                                    predicted_model=model,
                                                    brand_confidence=float(cnn_confidence),
                                                    model_confidence=float(cnn_confidence),
                                                    all_predictions=all_predictions
                                                )
                                            except Exception as e:
                                                logger.warning(f"Could not insert detection detail: {e}")
                                        
                                        logger.info(f"Détection enregistrée en base de données: {brand} {model} (ID: {detection_id})")
                                    except Exception as e:
                                        logger.error(f"Erreur lors de l'enregistrement en base de données: {e}")
                                        st.warning(f"⚠️ La détection n'a pas pu être enregistrée en base de données: {str(e)}")
                                else:
                                    logger.warning("DatabaseManager n'est pas disponible. La détection ne sera pas enregistrée.")
                                    st.warning("⚠️ La base de données n'est pas disponible. La détection ne sera pas enregistrée.")
                    else:
                        st.warning("No cars detected in the image. Please try another image.")
            else:
                with col2:
                    st.error(f"Error: {result.get('error', 'Unknown error')}")
