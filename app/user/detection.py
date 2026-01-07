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
        confidence = classification.get("confidence", 0) * 100
        
        # Draw thin bounding box (width=1 or 2 for visibility)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=2)
        
        # Simple label text
        label_text = f"{brand}"
        if model:
            label_text += f" {model}"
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
    """Display modern detection page"""
    
    # Modern header - Using explicit CSS to ensure visibility
     # VÉRIFIER SI LA DÉTECTION EST ACTIVÉE
    from app.config_manager import config_manager
    
    # Obtenir la configuration de détection
    detection_config = config_manager.get_detection_config()
    
    if not detection_config['enabled']:
        # Afficher un message que la détection est désactivée
        st.error("🚫 **La fonctionnalité de détection est temporairement désactivée**")
        st.info("L'administrateur a désactivé la détection d'images. Contactez le support pour plus d'informations.")
        
        # Afficher quand même l'interface mais désactivée
        st.markdown("""
        <style>
            .detection-header {
                text-align: center !important;
                padding: 30px 20px !important;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
                border-radius: 15px !important;
                margin-bottom: 30px !important;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2) !important;
            }
            .detection-header h1 {
                color: #FFFFFF !important;
                font-size: 2.8rem !important;
                margin: 0 !important;
                font-weight: 700 !important;
                text-shadow: 0 2px 8px rgba(0,0,0,0.5), 0 0 20px rgba(255,255,255,0.3) !important;
                display: block !important;
                visibility: visible !important;
                opacity: 1 !important;
                -webkit-text-stroke: 0.5px rgba(255,255,255,0.8) !important;
                text-stroke: 0.5px rgba(255,255,255,0.8) !important;
            }
            .detection-header p {
                color: #FFFFFF !important;
                font-size: 1.2rem !important;
                margin-top: 15px !important;
                margin-bottom: 0 !important;
                text-shadow: 0 1px 4px rgba(0,0,0,0.4), 0 0 10px rgba(255,255,255,0.2) !important;
                display: block !important;
                visibility: visible !important;
                opacity: 1 !important;
                font-weight: 500 !important;
            }
        </style>
        <div class="detection-header">
            <h1>🔍 Détection de Voitures</h1>
            <p>Identifiez les voitures en un instant avec l'intelligence artificielle</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Afficher le file uploader mais désactivé
        st.markdown("### 📤 Téléversez votre image")
        
        # Désactiver le file uploader avec CSS
        st.markdown("""
        <style>
        /* Désactiver visuellement le file uploader */
        .stFileUploader > div {
            opacity: 0.5;
            pointer-events: none;
            cursor: not-allowed;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # File uploader désactivé
        uploaded_file = st.file_uploader(
            "Glissez-déposez une image ou cliquez pour parcourir",
            type=["jpg", "jpeg", "png", "bmp"],
            help="**FONCTION DÉSACTIVÉE** - La détection est temporairement indisponible",
            disabled=True
        )
        
        # Bouton désactivé
        if st.button("🔍 Analyser l'image", disabled=True, help="Fonction désactivée"):
            pass
        
        st.warning("⚠️ Cette fonctionnalité a été désactivée par l'administrateur.")
        return
    
    # Si on arrive ici, la détection est activée
    # Reste du code normal...
    
    # Modern header - Using explicit CSS to ensure visibility
    st.markdown("""
    <style>
        .detection-header {
            text-align: center !important;
            padding: 30px 20px !important;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            border-radius: 15px !important;
            margin-bottom: 30px !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2) !important;
        }
        .detection-header h1 {
            color: #FFFFFF !important;
            font-size: 2.8rem !important;
            margin: 0 !important;
            font-weight: 700 !important;
            text-shadow: 0 2px 8px rgba(0,0,0,0.5), 0 0 20px rgba(255,255,255,0.3) !important;
            display: block !important;
            visibility: visible !important;
            opacity: 1 !important;
            -webkit-text-stroke: 0.5px rgba(255,255,255,0.8) !important;
            text-stroke: 0.5px rgba(255,255,255,0.8) !important;
        }
        .detection-header p {
            color: #FFFFFF !important;
            font-size: 1.2rem !important;
            margin-top: 15px !important;
            margin-bottom: 0 !important;
            text-shadow: 0 1px 4px rgba(0,0,0,0.4), 0 0 10px rgba(255,255,255,0.2) !important;
            display: block !important;
            visibility: visible !important;
            opacity: 1 !important;
            font-weight: 500 !important;
        }
    </style>
    <div class="detection-header">
        <h1>🔍 Détection de Voitures</h1>
        <p>Identifiez les voitures en un instant avec l'intelligence artificielle</p>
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
    
    # File uploader with modern styling
    st.markdown("### 📤 Téléversez votre image")
    uploaded_file = st.file_uploader(
        "Glissez-déposez une image ou cliquez pour parcourir",
        type=["jpg", "jpeg", "png", "bmp"],
        help="Formats supportés : JPG, JPEG, PNG, BMP"
    )
    
    if uploaded_file is not None:
        # Read and process image
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Show processing status
        with st.spinner("🔍 Analyse en cours..."):
            result = pipeline.predict_from_array(image_rgb)
        
        if result.get("success"):
            num_cars = result.get("num_cars", 0)
            
            if num_cars > 0:
                # Get detections and classifications
                detections = result.get("detections", [])
                classifications = [d.get("classification", {}) for d in detections]
                
                # Draw beautiful bounding boxes
                result_image = draw_beautiful_bbox(image_rgb, detections, classifications)
                
                # Main display area
                col1, col2 = st.columns([1.2, 1])
                
                with col1:
                    st.markdown("### 📷 Image Analysée")
                    st.image(result_image, use_container_width=True)
                
                with col2:
                    st.markdown("### 📊 Résultats")
                    
                    # Summary card
                    st.markdown(f"""
                    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                padding: 25px; border-radius: 15px; color: white; text-align: center; margin-bottom: 20px;'>
                        <h2 style='color: white; margin: 0; font-size: 2.5rem;'>{num_cars}</h2>
                        <p style='color: rgba(255,255,255,0.9); margin: 5px 0 0 0; font-size: 1.1rem;'>
                            {'voiture détectée' if num_cars == 1 else 'voitures détectées'}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Display each car's information
                    for i, detection in enumerate(detections):
                        classification = detection.get("classification", {})
                        brand = classification.get("brand", "Inconnu")
                        model = classification.get("model", "")
                        confidence = classification.get("confidence", 0) * 100
                        yolo_confidence = detection.get("confidence", 0) * 100
                        top_5 = classification.get("top_5", [])
                        
                        # Car card
                        colors = ["#667eea", "#48bb78", "#ed8936", "#9f7aea", "#38b2ac", "#f56565"]
                        car_color = colors[i % len(colors)]
                        
                        st.markdown(f"""
                        <div style='background: white; border-left: 5px solid {car_color}; 
                                    padding: 20px; border-radius: 10px; margin: 15px 0; 
                                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);'>
                            <h3 style='color: {car_color}; margin: 0 0 15px 0; font-size: 1.3rem;'>
                                🚗 Voiture {i + 1}
                            </h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Main info
                        col_brand, col_model = st.columns(2)
                        with col_brand:
                            st.metric("🏷️ Marque", brand)
                        with col_model:
                            st.metric("🚙 Modèle", model if model else "—")
                        
                        # Confidence metrics
                        col_cnn, col_yolo = st.columns(2)
                        with col_cnn:
                            if confidence > 0:
                                st.metric("📊 Confiance", f"{confidence:.1f}%")
                                st.progress(confidence / 100)
                            else:
                                st.metric("📊 Confiance", "—")
                        with col_yolo:
                            st.metric("🎯 Détection", f"{yolo_confidence:.0f}%")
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
                        cnn_confidence = first_classification.get("confidence", 0)
                        
                        if brand and brand != "Non disponible" and db_manager:
                            try:
                                image_shape = result.get("image_shape", ())
                                image_height = image_shape[0] if len(image_shape) > 0 else None
                                image_width = image_shape[1] if len(image_shape) > 1 else None
                                processing_time = result.get("processing_time", None)
                                image_size = uploaded_file.size if hasattr(uploaded_file, 'size') else None
                                
                                detection_id = db_manager.insert_detection(
                                    uploaded_file.name,
                                    brand,
                                    model,
                                    float(cnn_confidence),
                                    user_id=None,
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
                                
                                logger.info(f"Détection enregistrée: {brand} {model}")
                            except Exception as e:
                                logger.error(f"Erreur enregistrement DB: {e}")
            else:
                st.warning("🚫 Aucune voiture détectée dans l'image. Essayez avec une autre image.")
        else:
            error_msg = result.get("error", "Erreur inconnue")
            st.error(f"❌ Erreur lors de l'analyse: {error_msg}")
