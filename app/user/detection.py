"""
Car detection page - Modern and clean interface
"""
import streamlit as st
import cv2
import numpy as np
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
import io
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.predict import PredictionPipeline
from app.database import DatabaseManager
from src.logger import setup_logger
from app.config_manager import config_manager

logger = setup_logger(__name__)

def draw_beautiful_bbox(image, detections, classifications):
    """
    Draw simple, thin bounding boxes with labels on the image (like YOLO style)
    """
    # Convert to PIL Image for better drawing
    if isinstance(image, np.ndarray):
        pil_image = Image.fromarray(image)
    else:
        pil_image = image
    
    draw = ImageDraw.Draw(pil_image)
    
    # Yellow color like in the reference image (RGB)
    # Can also use different colors for different cars
    colors = [
        (255, 255, 0),      # Yellow (like reference image)
        (0, 255, 255),      # Cyan
        (255, 0, 255),      # Magenta
        (0, 255, 0),        # Green
        (255, 165, 0),      # Orange
        (255, 0, 0),        # Red
    ]
    
    # Try to load a font, fallback to default if not available
    try:
        font_size = max(16, int(pil_image.width / 50))
        # Try different font paths
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    for i, detection in enumerate(detections):
        bbox = detection.get("box", [])
        if len(bbox) != 4:
            continue
        
        x1, y1, x2, y2 = map(int, bbox)
        color = colors[i % len(colors)]
        
        # Get classification info
        classification = classifications[i] if i < len(classifications) else {}
        brand = classification.get("brand", "Car")
        model = classification.get("model", "")
        year = classification.get("year", None)
        class_name = classification.get("class_name", "")
        confidence = classification.get("confidence", 0) * 100
        
        # If year is not in classification, extract it from class_name
        if not year and class_name:
            from src.class_name_parser import parse_class_name
            parsed = parse_class_name(class_name)
            year = parsed.get("year")
        
        # Draw thin bounding box (width=1 or 2 for visibility)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=2)
        
        # Simple label text with brand, model, year, and confidence
        label_text = f"{brand}"
        if model:
            label_text += f" {model}"
        if year:
            # Convert year to string if it's not already
            year_str = str(year) if year else None
            if year_str:
                label_text += f" {year_str}"
        if confidence > 0:
            label_text += f" {confidence:.0f}%"
        
        # Calculate text size
        try:
            bbox_text = draw.textbbox((0, 0), label_text, font=font)
            text_width = bbox_text[2] - bbox_text[0]
            text_height = bbox_text[3] - bbox_text[1]
        except:
            # Fallback if textbbox not available
            text_width = len(label_text) * 8
            text_height = 20
        
        # Simple label background (same color as box, semi-transparent)
        label_y = max(0, y1 - text_height - 4)
        label_x1 = x1
        label_x2 = x1 + text_width + 10
        
        # Draw simple label background
        draw.rectangle(
            [label_x1, label_y, label_x2, y1],
            fill=color,
            outline=color
        )
        
        # Draw label text (black for better contrast on yellow)
        text_color = (0, 0, 0) if i == 0 else (255, 255, 255)  # Black on yellow, white on others
        try:
            draw.text(
                (label_x1 + 5, label_y + 2),
                label_text,
                fill=text_color,
                font=font
            )
        except:
            draw.text(
                (label_x1 + 5, label_y + 2),
                label_text,
                fill=text_color
            )
    
    return np.array(pil_image)

def show_detection():
    """Display modern and fun detection page"""
    
    # ============================================
    # VÉRIFICATION D'ACCÈS À LA DÉTECTION
    # ============================================
    try:
        # Récupérer la configuration (comme pour le chatbot)
        detection_config = config_manager.get_detection_config()
        detection_enabled = detection_config.get('enabled', True)
        
        if not detection_enabled:
            # Page de maintenance stylée
            st.markdown("""
            <style>
            .maintenance-container {
                text-align: center;
                padding: 80px 20px;
                background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
                border-radius: 25px;
                color: white;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                margin: 40px auto;
                max-width: 800px;
            }
            .maintenance-icon {
                font-size: 80px;
                margin-bottom: 20px;
                animation: pulse 2s infinite;
            }
            @keyframes pulse {
                0% { transform: scale(1); }
                50% { transform: scale(1.1); }
                100% { transform: scale(1); }
            }
            </style>
            
            <div class='maintenance-container'>
                <div class='maintenance-icon'>🔧</div>
                <h1 style='font-size: 36px; margin-bottom: 15px;'>Fonctionnalité en maintenance</h1>
                <p style='font-size: 18px; opacity: 0.9; max-width: 600px; margin: 0 auto 30px auto;'>
                    La détection de voitures est temporairement indisponible pour maintenance technique.
                    Notre équipe travaille activement à rétablir le service.
                </p>
                <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 15px; max-width: 500px; margin: 0 auto;'>
                    <p style='margin: 0; font-size: 14px;'>📞 <strong>Support :</strong> support@carrecognition.com</p>
                    <p style='margin: 10px 0 0 0; font-size: 14px;'>🕒 <strong>Estimation :</strong> Disponible prochainement</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Options alternatives
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Vérifier le statut", use_container_width=True):
                    st.rerun()
            with col2:
                if st.button("💬 Utiliser le chatbot", use_container_width=True):
                    from app.core.state_manager import StateManager
                    StateManager.set("user_page", "Chatbot")
                    st.rerun()
            
            return  # STOPPEZ ICI - pas d'accès à la détection
    except Exception as e:
        logger.warning(f"Erreur vérification accès détection: {e}")
        # Continuer en cas d'erreur
    
    # Modern animated header with fun effects
    st.markdown("""
    <style>
        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
        @keyframes gradient {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        @keyframes shine {
            0% { background-position: -200% center; }
            100% { background-position: 200% center; }
        }
        
        .detection-header {
            text-align: center !important;
            padding: 40px 20px !important;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
            background-size: 200% 200% !important;
            animation: gradient 8s ease infinite !important;
            border-radius: 20px !important;
            margin-bottom: 30px !important;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4), 0 0 60px rgba(118, 75, 162, 0.2) !important;
            position: relative !important;
            overflow: hidden !important;
        }
        .detection-header::before {
            content: '' !important;
            position: absolute !important;
            top: -50% !important;
            left: -50% !important;
            width: 200% !important;
            height: 200% !important;
            background: linear-gradient(45deg, transparent, rgba(255,255,255,0.1), transparent) !important;
            animation: shine 3s infinite !important;
        }
        .detection-header h1 {
            color: #FFFFFF !important;
            font-size: 3rem !important;
            margin: 0 !important;
            font-weight: 800 !important;
            text-shadow: 0 4px 15px rgba(0,0,0,0.3), 0 0 30px rgba(255,255,255,0.5) !important;
            display: block !important;
            visibility: visible !important;
            opacity: 1 !important;
            animation: float 3s ease-in-out infinite !important;
            position: relative !important;
            z-index: 1 !important;
        }
        .detection-header p {
            color: rgba(255,255,255,0.95) !important;
            font-size: 1.3rem !important;
            margin-top: 15px !important;
            margin-bottom: 0 !important;
            text-shadow: 0 2px 8px rgba(0,0,0,0.3) !important;
            display: block !important;
            visibility: visible !important;
            opacity: 1 !important;
            font-weight: 500 !important;
            position: relative !important;
            z-index: 1 !important;
        }
        .upload-area {
            border: 3px dashed #667eea !important;
            border-radius: 20px !important;
            padding: 40px !important;
            text-align: center !important;
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
            transition: all 0.3s ease !important;
            margin: 20px 0 !important;
        }
        .upload-area:hover {
            border-color: #764ba2 !important;
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%) !important;
            transform: translateY(-5px) !important;
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.2) !important;
        }
        .result-card {
            background: white !important;
            border-radius: 20px !important;
            padding: 25px !important;
            margin: 15px 0 !important;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1) !important;
            transition: all 0.3s ease !important;
            border-left: 5px solid #667eea !important;
        }
        .result-card:hover {
            transform: translateY(-5px) !important;
            box-shadow: 0 10px 30px rgba(0,0,0,0.15) !important;
        }
        .car-badge {
            display: inline-block !important;
            padding: 8px 16px !important;
            background: linear-gradient(135deg, #667eea, #764ba2) !important;
            color: white !important;
            border-radius: 20px !important;
            font-weight: 600 !important;
            margin: 5px !important;
            animation: pulse 2s ease-in-out infinite !important;
        }
        .stat-box {
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%) !important;
            border-radius: 15px !important;
            padding: 20px !important;
            text-align: center !important;
            border: 2px solid transparent !important;
            transition: all 0.3s ease !important;
        }
        .stat-box:hover {
            border-color: #667eea !important;
            transform: scale(1.05) !important;
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2) !important;
        }
    </style>
    <div class="detection-header">
        <h1>🚗 Détection Intelligente de Voitures</h1>
        <p>✨ Identifiez les voitures en un instant avec l'IA ✨</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize pipeline using StateManager (centralized, persistent)
    from app.core.state_manager import StateManager
    
    # Get pipeline (will initialize if needed, only once)
    # Show loading indicator if initializing
    if StateManager.get("pipeline_initializing", False):
        with st.spinner("🔄 Initialisation du pipeline ML en cours... Cela peut prendre quelques secondes..."):
            # Wait a bit and check again
            import time
            time.sleep(0.5)
            pipeline = StateManager.get_pipeline()
    else:
        pipeline = StateManager.get_pipeline()
    
    # Initialize database
    try:
        db_manager = StateManager.get_db_manager()
    except Exception as e:
        logger.error(f"Erreur initialisation DatabaseManager: {e}")
        db_manager = None
    
    # Show error if pipeline not available
    if pipeline is None:
        st.error("⚠️ **Le système de détection n'est pas disponible pour le moment**")
        
        # Diagnostic section
        with st.expander("🔍 Diagnostic", expanded=True):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                try:
                    import tensorflow as tf
                    st.success("✅ TensorFlow installé")
                except ImportError:
                    st.error("❌ TensorFlow non installé")
            
            with col2:
                from pathlib import Path
                model_path = Path("models/car_cnn.h5")
                if model_path.exists():
                    size_mb = model_path.stat().st_size / (1024 * 1024)
                    st.success(f"✅ Modèle CNN trouvé ({size_mb:.1f} MB)")
                else:
                    st.error("❌ Modèle CNN introuvable")
                    st.info("💡 Le modèle doit être dans: models/car_cnn.h5")
            
            with col3:
                try:
                    from ultralytics import YOLO
                    st.success("✅ YOLO disponible")
                except ImportError:
                    st.error("❌ YOLO non installé")
            
            # Show error details from StateManager
            pipeline_error = StateManager.get("pipeline_error")
            if pipeline_error:
                st.markdown("---")
                st.error(f"**Erreur d'initialisation:** {pipeline_error}")
                pipeline_error_trace = StateManager.get("pipeline_error_trace")
                if pipeline_error_trace:
                    with st.expander("📋 Détails techniques", expanded=False):
                        st.code(pipeline_error_trace, language="python")
            
            # Solutions
            st.markdown("---")
            st.markdown("**💡 Solutions possibles:**")
            st.markdown("""
            1. **Installer les dépendances manquantes:**
               ```bash
               pip install tensorflow ultralytics scipy
               ```
            
            2. **Vérifier que le modèle existe:**
               - Le fichier `models/car_cnn.h5` doit exister
               - Si absent, entraînez le modèle avec le notebook `03_train_cnn.ipynb`
            
            3. **Redémarrer Streamlit:**
               - Arrêtez Streamlit (Ctrl+C)
               - Relancez: `streamlit run app/app.py`
            """)
        
        col_retry1, col_retry2 = st.columns(2)
        with col_retry1:
            if st.button("🔄 Réessayer l'initialisation", type="primary", use_container_width=True):
                # Clear pipeline state to force re-initialization
                StateManager.delete("pipeline")
                StateManager.delete("pipeline_initialized")
                StateManager.delete("pipeline_init_failed")
                StateManager.delete("pipeline_error")
                StateManager.delete("pipeline_error_trace")
                st.rerun()
        
        with col_retry2:
            if st.button("🔄 Forcer Legacy", use_container_width=True):
                # Force legacy architecture
                try:
                    with st.spinner("Initialisation avec architecture legacy..."):
                        # Clear state first
                        StateManager.delete("pipeline")
                        StateManager.delete("pipeline_initialized")
                        StateManager.delete("pipeline_init_failed")
                        
                        # Force legacy initialization
                        from src.predict import PredictionPipeline
                        pipeline = PredictionPipeline(use_new_architecture=False)
                        StateManager.set("pipeline", pipeline)
                        StateManager.set("pipeline_initialized", True)
                        StateManager.set("pipeline_init_failed", False)
                        StateManager.set("pipeline_error", None)
                    st.success("✅ Pipeline initialisé avec architecture legacy!")
                    st.rerun()
                except Exception as e:
                    import traceback
                    st.error(f"❌ Erreur: {str(e)}")
                    logger.error(f"Erreur lors de l'initialisation forcée legacy: {e}")
                    logger.error(f"Traceback: {traceback.format_exc()}")
        
        return
    
    # Fun upload section
    st.markdown("""
    <div class="upload-area">
        <h2 style='color: #667eea; margin-bottom: 10px;'>📸 Prêt à analyser ?</h2>
        <p style='color: #6b7280; font-size: 1.1rem;'>Glissez votre image ici ou cliquez pour explorer</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Upload section with refresh button
    # Initialize upload counter to force widget reset
    if "upload_counter" not in st.session_state:
        st.session_state.upload_counter = 0
    
    col_upload, col_refresh = st.columns([3, 1])
    with col_upload:
        # Use dynamic key based on counter to force reset
        upload_key = f"detection_file_uploader_{st.session_state.upload_counter}"
        uploaded_file = st.file_uploader(
            " ",
            type=["jpg", "jpeg", "png", "bmp"],
            help="📷 Formats supportés : JPG, JPEG, PNG, BMP",
            label_visibility="collapsed",
            key=upload_key
        )
    with col_refresh:
        st.markdown("<br>", unsafe_allow_html=True)  # Align button with uploader
        if st.button("🔄 Analyser une autre image", type="primary", use_container_width=True, key="refresh_top"):
            # Increment counter to force widget reset with new key
            st.session_state.upload_counter += 1
            # Clear any old upload keys
            keys_to_delete = [k for k in st.session_state.keys() if k.startswith("detection_file_uploader_")]
            for key in keys_to_delete:
                del st.session_state[key]
            # Rerun to reset the page and show upload area again
            st.rerun()
    
    if uploaded_file is not None:
        # Read and process image
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Fun processing status with progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.markdown("""
        <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1)); 
                    border-radius: 15px; margin: 20px 0;'>
            <h3 style='color: #667eea; margin: 0;'>🔍 Analyse en cours...</h3>
            <p style='color: #6b7280; margin: 10px 0 0 0;'>L'IA scanne votre image avec attention</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Simulate progress
        for i in range(100):
            progress_bar.progress(i + 1)
            import time
            time.sleep(0.01)
        
        result = pipeline.predict_from_array(image_rgb)
        progress_bar.empty()
        status_text.empty()
        
        if result.get("success"):
            num_cars = result.get("num_cars", 0)
            
            if num_cars > 0:
                # Get detections and classifications
                detections = result.get("detections", [])
                classifications = [d.get("classification", {}) for d in detections]
                
                # Extract year from class_name if not in classification
                from src.class_name_parser import parse_class_name
                for i, classification in enumerate(classifications):
                    class_name = classification.get("class_name", "")
                    year = classification.get("year")
                    
                    # If year is not in classification, extract it from class_name
                    if not year and class_name:
                        parsed = parse_class_name(class_name)
                        year = parsed.get("year")
                        # Update classification with extracted year
                        classifications[i]["year"] = year
                    
                    logger.info(f"🔍 DETECTION DEBUG Car {i+1}: class_name='{class_name}', year={year}, brand={classification.get('brand')}, model={classification.get('model')}")
                
                # Draw beautiful bounding boxes
                result_image = draw_beautiful_bbox(image_rgb, detections, classifications)
                
                # Summary card as info banner at the top
                emoji = "🚗" if num_cars == 1 else "🚗🚗" if num_cars == 2 else "🚗🚗🚗"
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%); 
                            background-size: 200% 200%;
                            animation: gradient 5s ease infinite;
                            padding: 20px; border-radius: 15px; color: white; text-align: center; 
                            margin-bottom: 20px; box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);'>
                    <div style='display: flex; align-items: center; justify-content: center; gap: 15px;'>
                        <div style='font-size: 2.5rem; animation: pulse 2s ease-in-out infinite;'>
                            {emoji}
                        </div>
                        <div>
                            <h2 style='color: white; margin: 0; font-size: 2rem; font-weight: 800; text-shadow: 0 2px 10px rgba(0,0,0,0.3);'>
                                {num_cars} {'voiture détectée ! 🎉' if num_cars == 1 else 'voitures détectées ! 🎉'}
                            </h2>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Image display
                st.markdown("""
                <div style='background: linear-gradient(135deg, #667eea, #764ba2); padding: 15px; border-radius: 15px; 
                            margin-bottom: 15px; text-align: center;'>
                    <h3 style='color: white; margin: 0; font-size: 1.5rem;'>📷 Image Analysée</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # Use fixed width for single car, full width for multiple cars
                if num_cars == 1:
                    # Center the image with fixed width (600px)
                    col_left, col_center, col_right = st.columns([1, 2, 1])
                    with col_center:
                        st.image(result_image, width=600)
                else:
                    # Multiple cars: use full width
                    st.image(result_image, use_container_width=True)
                
                st.markdown("---")
                
                st.markdown("### 📊 Détails des Voitures Détectées")
                
                # Display cars horizontally
                # Create columns based on number of cars (max 3 per row for better readability)
                num_cars_display = len(detections)
                cols_per_row = min(3, num_cars_display)
                
                # For single car, center the details with fixed width
                if num_cars == 1:
                    col_left, col_center, col_right = st.columns([1, 2, 1])
                    details_container = col_center
                else:
                    details_container = st.container()
                
                with details_container:
                    # Display each car's information in horizontal layout
                    for row_start in range(0, num_cars_display, cols_per_row):
                        row_cars = detections[row_start:row_start + cols_per_row]
                        cols = st.columns(len(row_cars))
                        
                        for col_idx, (col, detection) in enumerate(zip(cols, row_cars)):
                            i = row_start + col_idx
                            classification = detection.get("classification", {})
                            brand = classification.get("brand", "Inconnu")
                            model = classification.get("model", "")
                            year = classification.get("year", None)
                            
                            # If year is not in classification, extract it from class_name
                            if not year:
                                class_name = classification.get("class_name", "")
                                if class_name:
                                    from src.class_name_parser import parse_class_name
                                    parsed = parse_class_name(class_name)
                                    year = parsed.get("year")
                            confidence = classification.get("confidence", 0) * 100
                            yolo_confidence = detection.get("confidence", 0) * 100
                            top_5 = classification.get("top_5", [])
                            
                            # Fun animated car card
                            colors = ["#667eea", "#48bb78", "#ed8936", "#9f7aea", "#38b2ac", "#f56565"]
                            car_emojis = ["🚗", "🚙", "🚕", "🚐", "🚚", "🏎️"]
                            car_color = colors[i % len(colors)]
                            car_emoji = car_emojis[i % len(car_emojis)]
                            
                            with col:
                                # Car header card
                                st.markdown(f"""
                                <div class="result-card" style='border-left-color: {car_color}; margin-bottom: 20px;'>
                                    <div style='display: flex; align-items: center;'>
                                        <span style='font-size: 2.5rem; margin-right: 15px; animation: float 3s ease-in-out infinite;'>
                                            {car_emoji}
                                        </span>
                                        <h3 style='color: {car_color}; margin: 0; font-size: 1.5rem; font-weight: 700;'>
                                            Voiture {i + 1}
                                        </h3>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Brand, Model, and Year in 3 columns
                                col_brand, col_model, col_year = st.columns(3)
                                with col_brand:
                                    st.markdown(f"""
                                    <div class="stat-box" style='margin-bottom: 15px;'>
                                        <div style='font-size: 1.5rem; margin-bottom: 8px;'>🏷️</div>
                                        <div style='font-size: 0.9rem; color: #6b7280; margin-bottom: 5px;'>Marque</div>
                                        <div style='font-size: 1.3rem; font-weight: 700; color: {car_color};'>{brand}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                with col_model:
                                    st.markdown(f"""
                                    <div class="stat-box" style='margin-bottom: 15px;'>
                                        <div style='font-size: 1.5rem; margin-bottom: 8px;'>🚙</div>
                                        <div style='font-size: 0.9rem; color: #6b7280; margin-bottom: 5px;'>Modèle</div>
                                        <div style='font-size: 1.3rem; font-weight: 700; color: {car_color};'>{model if model else "—"}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                with col_year:
                                    # Convert year to string for display
                                    year_display = str(year) if year else "—"
                                    st.markdown(f"""
                                    <div class="stat-box" style='margin-bottom: 15px;'>
                                        <div style='font-size: 1.5rem; margin-bottom: 8px;'>📅</div>
                                        <div style='font-size: 0.9rem; color: #6b7280; margin-bottom: 5px;'>Année</div>
                                        <div style='font-size: 1.3rem; font-weight: 700; color: {car_color};'>{year_display}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                # Confidence metrics side by side
                                col_cnn, col_yolo = st.columns(2)
                                with col_cnn:
                                    if confidence > 0:
                                        st.markdown(f"""
                                        <div style='background: #f8f9fa; padding: 12px; border-radius: 10px; margin-bottom: 10px;'>
                                            <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                                                <span style='font-weight: 600; color: #374151; font-size: 0.9rem;'>📊 CNN</span>
                                                <span style='font-weight: 700; color: {car_color}; font-size: 1.1rem;'>{confidence:.1f}%</span>
                                            </div>
                                        </div>
                                        """, unsafe_allow_html=True)
                                        st.progress(confidence / 100)
                                    else:
                                        st.markdown("""
                                        <div style='background: #f8f9fa; padding: 12px; border-radius: 10px; margin-bottom: 10px; text-align: center;'>
                                            <span style='color: #9ca3af; font-size: 0.9rem;'>📊 CNN N/A</span>
                                        </div>
                                        """, unsafe_allow_html=True)
                                
                                with col_yolo:
                                    st.markdown(f"""
                                    <div style='background: #f8f9fa; padding: 12px; border-radius: 10px; margin-bottom: 10px;'>
                                        <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                                            <span style='font-weight: 600; color: #374151; font-size: 0.9rem;'>🎯 YOLO</span>
                                            <span style='font-weight: 700; color: {car_color}; font-size: 1.1rem;'>{yolo_confidence:.0f}%</span>
                                        </div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    st.progress(yolo_confidence / 100)
                                
                                # Top 5 predictions (collapsible)
                                if top_5 and len(top_5) > 0:
                                    with st.expander("🔝 Top 5 Prédictions", expanded=False):
                                        for rank, pred in enumerate(top_5[:5], 1):
                                            pred_name = pred.get("class_name", "")
                                            pred_conf = pred.get("confidence", 0) * 100
                                            
                                            # Parse class name
                                            try:
                                                from src.class_name_parser import parse_class_name
                                                parsed = parse_class_name(pred_name)
                                                pred_brand = parsed.get("brand", "")
                                                pred_model = parsed.get("model", "")
                                            except:
                                                pred_brand = pred_name.split()[0] if pred_name else ""
                                                pred_model = " ".join(pred_name.split()[1:]) if len(pred_name.split()) > 1 else ""
                                            
                                            badge = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
                                            
                                            st.markdown(f"""
                                            <div style='padding: 10px; margin: 5px 0; background: #f8f9fa; border-radius: 8px;'>
                                                <strong>{badge} {pred_brand} {pred_model}</strong>
                                                <div style='float: right; color: #667eea; font-weight: bold;'>{pred_conf:.1f}%</div>
                                            </div>
                                            """, unsafe_allow_html=True)
                    
                    # Add spacing between rows
                    if row_start + cols_per_row < num_cars_display:
                        st.markdown("<br>", unsafe_allow_html=True)
                
                st.markdown("---")
                
                # PDF Export button
                st.markdown("### 📄 Export PDF")
                col_pdf1, col_pdf2 = st.columns([2, 1])
                with col_pdf1:
                    if st.button("📥 Générer le rapport PDF", type="primary", use_container_width=True):
                            try:
                                from src.report_generator import PDFReportGenerator
                                from pathlib import Path
                                import tempfile
                                
                                # Check if reportlab is available
                                try:
                                    from reportlab.lib import colors
                                    reportlab_available = True
                                except ImportError:
                                    reportlab_available = False
                                    st.error("❌ Le module `reportlab` n'est pas installé.")
                                    st.info("💡 Installez-le avec: `pip install reportlab`")
                                    st.code("pip install reportlab", language="bash")
                                
                                if reportlab_available:
                                    # Create reports directory if it doesn't exist
                                    reports_dir = Path("reports")
                                    reports_dir.mkdir(exist_ok=True)
                                    
                                    # Generate unique filename
                                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                                    pdf_filename = f"rapport_detection_{timestamp}.pdf"
                                    pdf_path = reports_dir / pdf_filename
                                    
                                    # Generate PDF
                                    with st.spinner("📄 Génération du rapport PDF..."):
                                        generator = PDFReportGenerator()
                                        success = generator.generate_report(
                                            detection_result=result,
                                            output_path=pdf_path,
                                            result_image=result_image,
                                            language="fr"
                                        )
                                    
                                    if success and pdf_path.exists() and pdf_path.stat().st_size > 0:
                                        # Read PDF bytes
                                        with open(pdf_path, "rb") as pdf_file:
                                            pdf_bytes = pdf_file.read()
                                        
                                        file_size = pdf_path.stat().st_size
                                        
                                        # Save to database
                                        report_id = -1
                                        if db_manager:
                                            try:
                                                # Get detection_id from the first detection if available
                                                detection_id = None
                                                if detections and len(detections) > 0:
                                                    # Try to get detection_id from session state or create a new one
                                                    # For now, we'll use None and link later if needed
                                                    pass
                                                
                                                # Create summary
                                                summary = f"Rapport de détection: {num_cars} voiture(s) détectée(s)"
                                                if detections:
                                                    first_brand = detections[0].get("classification", {}).get("brand", "")
                                                    first_model = detections[0].get("classification", {}).get("model", "")
                                                    if first_brand:
                                                        summary += f" - {first_brand}"
                                                        if first_model:
                                                            summary += f" {first_model}"
                                                
                                                report_id = db_manager.insert_pdf_report(
                                                    detection_id=detection_id,
                                                    report_filename=pdf_filename,
                                                    report_path=str(pdf_path),
                                                    file_size=file_size,
                                                    num_cars_detected=num_cars,
                                                    language="fr",
                                                    report_summary=summary,
                                                    user_id=None  # TODO: Get from session if user is logged in
                                                )
                                            except Exception as db_error:
                                                logger.warning(f"Could not save PDF report to database: {db_error}")
                                        
                                        # Download button only (no preview/consultation)
                                        st.download_button(
                                            label="⬇️ Télécharger le PDF",
                                            data=pdf_bytes,
                                            file_name=pdf_filename,
                                            mime="application/pdf",
                                            use_container_width=True,
                                            type="primary"
                                        )
                                        
                                        st.success(f"✅ Rapport PDF généré avec succès! ({file_size:,} bytes)")
                                        
                                        # Store PDF path in session state for history
                                        if 'generated_reports' not in st.session_state:
                                            st.session_state.generated_reports = []
                                        st.session_state.generated_reports.append({
                                            'filename': pdf_filename,
                                            'path': str(pdf_path),
                                            'size': file_size,
                                            'num_cars': num_cars,
                                            'timestamp': timestamp,
                                            'report_id': report_id
                                        })
                                    else:
                                        error_details = "Le fichier PDF n'a pas été créé."
                                        if pdf_path.exists():
                                            error_details = f"Le fichier existe mais la génération a échoué. Taille: {pdf_path.stat().st_size} bytes"
                                        st.error(f"❌ Erreur lors de la génération du PDF: {error_details}")
                                        logger.error(f"PDF generation failed. Success={success}, Path exists={pdf_path.exists() if pdf_path else False}")
                            except ImportError as ie:
                                st.error(f"❌ Erreur d'import: {str(ie)}")
                                st.info("💡 Installez les dépendances avec: `pip install reportlab`")
                                logger.error(f"Import error: {ie}")
                            except Exception as e:
                                import traceback
                                error_trace = traceback.format_exc()
                                st.error(f"❌ Erreur: {str(e)}")
                                with st.expander("📋 Détails de l'erreur", expanded=False):
                                    st.code(error_trace, language="python")
                                logger.error(f"Erreur génération PDF: {e}\n{error_trace}")
                
                st.markdown("---")
                
                # Save to database (first car only)
                if len(detections) > 0:
                    first_detection = detections[0]
                    first_classification = classifications[0]
                    brand = first_classification.get("brand", "")
                    model = first_classification.get("model", "")
                    year = first_classification.get("year", None)
                    class_name = first_classification.get("class_name", "")
                    cnn_confidence = first_classification.get("confidence", 0)
                    
                    # If year is not in classification, extract it from class_name
                    if not year and class_name:
                        from src.class_name_parser import parse_class_name
                        parsed = parse_class_name(class_name)
                        year = parsed.get("year")
                    
                    # Debug: Log classification data
                    logger.info(f"🔍 CLASSIFICATION DATA: brand={brand}, model={model}, year={year}, class_name={class_name}")
                    
                    if brand and brand != "Non disponible" and db_manager:
                        try:
                            image_shape = result.get("image_shape", ())
                            image_height = image_shape[0] if len(image_shape) > 0 else None
                            image_width = image_shape[1] if len(image_shape) > 1 else None
                            processing_time = result.get("processing_time", None)
                            image_size = uploaded_file.size if hasattr(uploaded_file, 'size') else None
                            
                            # Récupérer l'ID utilisateur depuis la session
                            current_user = StateManager.get("current_user")
                            user_id = current_user.get("id") if current_user and isinstance(current_user, dict) else None
                            
                            detection_id = db_manager.insert_detection(
                                uploaded_file.name,
                                brand,
                                model,
                                float(cnn_confidence),
                                user_id=user_id,
                                processing_time=processing_time,
                                image_width=image_width,
                                image_height=image_height,
                                image_size=image_size,
                                processed_filename=uploaded_file.name
                            )
                            
                            if detection_id > 0:
                                bbox = first_detection.get("box", None)
                                if bbox:
                                    top_5_data = None
                                    if top_5:
                                        top_5_data = {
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
                                        bbox_confidence=first_detection.get("confidence", 0),
                                        predicted_brand=brand,
                                        predicted_model=model,
                                        brand_confidence=float(cnn_confidence),
                                        model_confidence=float(cnn_confidence),
                                        all_predictions=top_5_data
                                    )
                            
                            # Include year in log if available
                            car_name = f"{brand} {model}"
                            if year:
                                car_name += f" {year}"
                            logger.info(f"Détection enregistrée: {car_name}")
                        except Exception as e:
                            logger.error(f"Erreur enregistrement DB: {e}")
            else:
                st.markdown("""
                <div style='background: linear-gradient(135deg, #fef3c7, #fde68a); padding: 30px; border-radius: 20px; 
                            text-align: center; border: 3px solid #f59e0b; margin: 20px 0;'>
                    <div style='font-size: 4rem; margin-bottom: 15px;'>🔍</div>
                    <h3 style='color: #92400e; margin: 0 0 10px 0; font-size: 1.8rem;'>Aucune voiture détectée</h3>
                    <p style='color: #78350f; font-size: 1.1rem; margin: 0;'>
                        Essayez avec une autre image contenant des voitures ! 🚗
                    </p>
                </div>
                """, unsafe_allow_html=True)
        else:
            error_msg = result.get("error", "Erreur inconnue")
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #fee2e2, #fecaca); padding: 30px; border-radius: 20px; 
                        text-align: center; border: 3px solid #ef4444; margin: 20px 0;'>
                <div style='font-size: 4rem; margin-bottom: 15px;'>😔</div>
                <h3 style='color: #991b1b; margin: 0 0 10px 0; font-size: 1.8rem;'>Oups ! Une erreur est survenue</h3>
                <p style='color: #7f1d1d; font-size: 1.1rem; margin: 0;'>
                    {error_msg}
                </p>
                <p style='color: #7f1d1d; font-size: 1rem; margin-top: 15px;'>
                    Essayez avec une autre image ou contactez le support si le problème persiste.
                </p>
            </div>
            """, unsafe_allow_html=True)
