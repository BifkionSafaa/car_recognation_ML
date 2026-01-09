"""
PDF Report Generator for Car Detection Results
Generates professional PDF reports from detection results
"""
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
import io
import numpy as np
from PIL import Image
import sys

# Try to import reportlab for PDF generation
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.units import inch, cm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.pdfgen import canvas
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

from src.logger import setup_logger

logger = setup_logger(__name__)


class PDFReportGenerator:
    """
    Generate professional PDF reports from car detection results
    """
    
    def __init__(self):
        if not REPORTLAB_AVAILABLE:
            logger.warning("reportlab not available. PDF generation will not work. Install with: pip install reportlab")
            # Set default None values to avoid AttributeError
            self.styles = None
            self.title_style = None
            self.subtitle_style = None
            self.body_style = None
            self.metadata_style = None
        else:
            self.styles = getSampleStyleSheet()
            self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the report"""
        if not REPORTLAB_AVAILABLE or not self.styles:
            return
        
        try:
            # Title style
            self.title_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1f4e79'),
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            # Subtitle style
            self.subtitle_style = ParagraphStyle(
                'CustomSubtitle',
                parent=self.styles['Heading2'],
                fontSize=16,
                textColor=colors.HexColor('#2e75b6'),
                spaceAfter=20,
                alignment=TA_LEFT,
                fontName='Helvetica-Bold'
            )
            
            # Body style
            self.body_style = ParagraphStyle(
                'CustomBody',
                parent=self.styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#333333'),
                spaceAfter=12,
                alignment=TA_LEFT,
                fontName='Helvetica'
            )
            
            # Metadata style
            self.metadata_style = ParagraphStyle(
                'CustomMetadata',
                parent=self.styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#666666'),
                spaceAfter=6,
                alignment=TA_LEFT,
                fontName='Helvetica'
            )
        except Exception as e:
            logger.error(f"Error setting up custom styles: {e}")
            # Fallback to default styles
            self.title_style = self.styles['Heading1']
            self.subtitle_style = self.styles['Heading2']
            self.body_style = self.styles['Normal']
            self.metadata_style = self.styles['Normal']
    
    def generate_report(
        self,
        detection_result: Dict[str, Any],
        output_path: Path,
        image_path: Optional[Path] = None,
        result_image: Optional[np.ndarray] = None,
        language: str = "fr"
    ) -> bool:
        """
        Generate a PDF report from detection results
        
        Args:
            detection_result: Dictionary containing detection results from ML pipeline
            output_path: Path where to save the PDF
            image_path: Optional path to original image
            result_image: Optional numpy array of annotated result image
            language: Language for report ("fr" or "en")
        
        Returns:
            True if successful, False otherwise
        """
        if not REPORTLAB_AVAILABLE:
            logger.error("reportlab not available. Cannot generate PDF.")
            return False
        
        try:
            # Verify styles are initialized
            if not self.title_style or not self.subtitle_style or not self.body_style or not self.metadata_style:
                logger.error("PDF styles not initialized. reportlab may not be available.")
                return False
            
            # Create PDF document
            doc = SimpleDocTemplate(
                str(output_path),
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2*cm,
                bottomMargin=2*cm
            )
            
            # Build content
            story = []
            
            try:
                # 1. Title
                title_text = "Rapport de Détection de Voitures" if language == "fr" else "Car Detection Report"
                story.append(Paragraph(title_text, self.title_style))
                story.append(Spacer(1, 0.3*cm))
                
                # 2. Metadata
                metadata_content = self._generate_metadata_section(detection_result, language)
                if metadata_content:
                    story.extend(metadata_content)
                    story.append(Spacer(1, 0.5*cm))
                
                # 3. Summary
                summary_content = self._generate_summary_section(detection_result, language)
                if summary_content:
                    story.extend(summary_content)
                    story.append(Spacer(1, 0.5*cm))
                
                # 4. Image
                if result_image is not None:
                    try:
                        image_content = self._generate_image_section(result_image, language)
                        if image_content:
                            story.extend(image_content)
                            story.append(Spacer(1, 0.5*cm))
                    except Exception as img_error:
                        logger.warning(f"Could not add result image to PDF: {img_error}")
                        # Continue without image
                
                if image_path and image_path.exists() and not result_image:
                    try:
                        image_content = self._generate_image_section_from_path(image_path, language)
                        if image_content:
                            story.extend(image_content)
                            story.append(Spacer(1, 0.5*cm))
                    except Exception as img_error:
                        logger.warning(f"Could not add image from path to PDF: {img_error}")
                
                # 5. Detections table
                if detection_result.get("detections"):
                    try:
                        table_content = self._generate_detections_table(detection_result["detections"], language)
                        if table_content:
                            story.extend(table_content)
                            story.append(Spacer(1, 0.5*cm))
                    except Exception as table_error:
                        logger.warning(f"Could not add detections table to PDF: {table_error}")
                        # Add simple text instead
                        det_label = "Détections" if language == "fr" else "Detections"
                        story.append(Paragraph(f"<b>{det_label}:</b> {len(detection_result['detections'])} voiture(s)", self.body_style))
                
                # 6. Detailed information
                if detection_result.get("detections"):
                    try:
                        details_content = self._generate_detailed_section(detection_result["detections"], language)
                        if details_content:
                            story.extend(details_content)
                    except Exception as details_error:
                        logger.warning(f"Could not add detailed section to PDF: {details_error}")
                
                # Verify story is not empty
                if not story:
                    logger.error("PDF story is empty. Cannot generate PDF.")
                    return False
                
                # Build PDF with error handling
                logger.info(f"Building PDF with {len(story)} elements...")
                try:
                    # Ensure output directory exists
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Build PDF
                    doc.build(story)
                    
                    # Verify PDF was created and has content
                    if not output_path.exists():
                        logger.error(f"PDF file was not created at {output_path}")
                        return False
                    
                    file_size = output_path.stat().st_size
                    if file_size == 0:
                        logger.error(f"PDF file is empty (0 bytes) at {output_path}")
                        # Try to get more info about what went wrong
                        logger.error(f"Story had {len(story)} elements")
                        return False
                    
                    logger.info(f"PDF report generated successfully: {output_path} (size: {file_size} bytes)")
                    return True
                    
                except Exception as build_exception:
                    logger.error(f"Exception during doc.build(): {build_exception}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # Try to delete empty file
                    try:
                        if output_path.exists() and output_path.stat().st_size == 0:
                            output_path.unlink()
                    except:
                        pass
                    return False
                
            except Exception as build_error:
                logger.error(f"Error building PDF content: {build_error}")
                import traceback
                logger.error(traceback.format_exc())
                return False
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _generate_metadata_section(self, result: Dict[str, Any], language: str) -> List:
        """Generate metadata section (date, time, processing info)"""
        if not REPORTLAB_AVAILABLE or not self.metadata_style:
            return []
        story = []
        
        # Date and time
        now = datetime.now()
        date_label = "Date" if language == "fr" else "Date"
        time_label = "Heure" if language == "fr" else "Time"
        story.append(Paragraph(
            f"<b>{date_label}:</b> {now.strftime('%d/%m/%Y')} | <b>{time_label}:</b> {now.strftime('%H:%M:%S')}",
            self.metadata_style
        ))
        
        # Processing time
        if result.get("processing_time"):
            proc_label = "Temps de traitement" if language == "fr" else "Processing time"
            story.append(Paragraph(
                f"<b>{proc_label}:</b> {result['processing_time']:.2f}s",
                self.metadata_style
            ))
        
        # Image info
        if result.get("image_shape"):
            img_label = "Dimensions image" if language == "fr" else "Image dimensions"
            h, w = result["image_shape"][:2]
            story.append(Paragraph(
                f"<b>{img_label}:</b> {w} x {h} pixels",
                self.metadata_style
            ))
        
        # Cache status
        if result.get("cached") is not None:
            cache_label = "Résultat en cache" if language == "fr" else "Cached result"
            cache_status = "Oui" if result["cached"] else "Non"
            if language == "en":
                cache_status = "Yes" if result["cached"] else "No"
            story.append(Paragraph(
                f"<b>{cache_label}:</b> {cache_status}",
                self.metadata_style
            ))
        
        return story
    
    def _generate_summary_section(self, result: Dict[str, Any], language: str) -> List:
        """Generate summary section"""
        if not REPORTLAB_AVAILABLE or not self.body_style:
            return []
        story = []
        
        summary_title = "Résumé" if language == "fr" else "Summary"
        story.append(Paragraph(summary_title, self.subtitle_style))
        
        num_cars = result.get("num_cars", len(result.get("detections", [])))
        cars_label = "voiture(s) détectée(s)" if language == "fr" else "car(s) detected"
        story.append(Paragraph(
            f"<b>{num_cars}</b> {cars_label}",
            self.body_style
        ))
        
        if result.get("yolo_time") and result.get("cnn_time"):
            yolo_label = "Détection YOLO" if language == "fr" else "YOLO detection"
            cnn_label = "Classification CNN" if language == "fr" else "CNN classification"
            story.append(Paragraph(
                f"<b>{yolo_label}:</b> {result['yolo_time']:.2f}s | <b>{cnn_label}:</b> {result['cnn_time']:.2f}s",
            self.body_style))
        
        return story
    
    def _generate_image_section(self, image: np.ndarray, language: str) -> List:
        """Generate image section from numpy array"""
        if not REPORTLAB_AVAILABLE or not self.subtitle_style:
            return []
        story = []
        
        image_title = "Image annotée" if language == "fr" else "Annotated Image"
        story.append(Paragraph(image_title, self.subtitle_style))
        
        try:
            # Convert numpy array to PIL Image
            if isinstance(image, np.ndarray):
                # Ensure image is in correct format (RGB, uint8)
                if image.dtype != np.uint8:
                    # Normalize to 0-255 if needed
                    if image.max() <= 1.0:
                        image = (image * 255).astype(np.uint8)
                    else:
                        image = image.astype(np.uint8)
                
                # Ensure RGB format (3 channels)
                if len(image.shape) == 2:
                    # Grayscale, convert to RGB
                    pil_image = Image.fromarray(image, mode='L').convert('RGB')
                elif image.shape[2] == 4:
                    # RGBA, convert to RGB
                    pil_image = Image.fromarray(image, mode='RGBA').convert('RGB')
                elif image.shape[2] == 3:
                    # Already RGB
                    pil_image = Image.fromarray(image, mode='RGB')
                else:
                    logger.warning(f"Unexpected image shape: {image.shape}, converting to RGB")
                    pil_image = Image.fromarray(image).convert('RGB')
            else:
                pil_image = image
                if not isinstance(pil_image, Image.Image):
                    pil_image = Image.fromarray(np.array(pil_image))
            
            # Resize if too large (max width 15cm)
            max_width = 15 * cm
            max_height = 10 * cm
            
            width, height = pil_image.size
            ratio = min(max_width / width, max_height / height, 1.0)
            
            if ratio < 1.0:
                new_width = int(width * ratio)
                new_height = int(height * ratio)
                pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Convert to bytes
            img_buffer = io.BytesIO()
            pil_image.save(img_buffer, format='PNG')
            img_buffer.seek(0)
            
            # Convert pixel dimensions to cm (assuming 72 DPI for reportlab)
            # 1 inch = 2.54 cm, and reportlab uses points (1/72 inch)
            # So: pixels / 72 * 2.54 = cm
            width_cm = (pil_image.width / 72.0) * 2.54
            height_cm = (pil_image.height / 72.0) * 2.54
            
            # Limit size to fit on page (max 15cm width)
            max_width_cm = 15
            if width_cm > max_width_cm:
                ratio = max_width_cm / width_cm
                width_cm = max_width_cm
                height_cm = height_cm * ratio
            
            # Add to PDF (convert cm to reportlab units)
            rl_image = RLImage(img_buffer, width=width_cm*cm, height=height_cm*cm)
            story.append(rl_image)
            
        except Exception as e:
            logger.warning(f"Could not add image to PDF: {e}")
            error_msg = "Image non disponible" if language == "fr" else "Image not available"
            story.append(Paragraph(error_msg, self.body_style))
        
        return story
    
    def _generate_image_section_from_path(self, image_path: Path, language: str) -> List:
        """Generate image section from file path"""
        try:
            pil_image = Image.open(image_path)
            return self._generate_image_section(pil_image, language)
        except Exception as e:
            logger.warning(f"Could not load image from path: {e}")
            story = []
            image_title = "Image annotée" if language == "fr" else "Annotated Image"
            story.append(Paragraph(image_title, self.subtitle_style))
            error_msg = "Image non disponible" if language == "fr" else "Image not available"
            story.append(Paragraph(error_msg, self.body_style))
            return story
    
    def _generate_detections_table(self, detections: List[Dict], language: str) -> List:
        """Generate detections table"""
        if not REPORTLAB_AVAILABLE or not self.subtitle_style:
            return []
        story = []
        
        table_title = "Détections" if language == "fr" else "Detections"
        story.append(Paragraph(table_title, self.subtitle_style))
        
        # Table headers
        headers = [
            "#" if language == "fr" else "#",
            "Marque" if language == "fr" else "Brand",
            "Modèle" if language == "fr" else "Model",
            "Confiance" if language == "fr" else "Confidence",
            "Classe" if language == "fr" else "Class"
        ]
        
        # Table data
        data = [headers]
        for i, detection in enumerate(detections, 1):
            classification = detection.get("classification", {})
            row = [
                str(i),
                classification.get("brand", "Unknown"),
                classification.get("model", "Unknown"),
                f"{classification.get('confidence', 0) * 100:.1f}%",
                detection.get("class", "car")
            ]
            data.append(row)
        
        # Create table
        table = Table(data, colWidths=[1*cm, 3*cm, 4*cm, 2.5*cm, 2.5*cm])
        table.setStyle(TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4e79')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Body
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        
        story.append(table)
        return story
    
    def _generate_detailed_section(self, detections: List[Dict], language: str) -> List:
        """Generate detailed information section for each detection"""
        if not REPORTLAB_AVAILABLE or not self.subtitle_style or not self.body_style:
            return []
        story = []
        
        details_title = "Détails des Détections" if language == "fr" else "Detection Details"
        story.append(Paragraph(details_title, self.subtitle_style))
        
        for i, detection in enumerate(detections, 1):
            classification = detection.get("classification", {})
            
            car_title = f"Voiture {i}" if language == "fr" else f"Car {i}"
            story.append(Paragraph(f"<b>{car_title}</b>", self.body_style))
            
            # Brand and model
            brand = classification.get("brand", "Unknown")
            model = classification.get("model", "Unknown")
            brand_label = "Marque" if language == "fr" else "Brand"
            model_label = "Modèle" if language == "fr" else "Model"
            story.append(Paragraph(
                f"<b>{brand_label}:</b> {brand} | <b>{model_label}:</b> {model}",
                self.body_style
            ))
            
            # Confidence
            confidence = classification.get("confidence", 0) * 100
            conf_label = "Confiance" if language == "fr" else "Confidence"
            story.append(Paragraph(
                f"<b>{conf_label}:</b> {confidence:.1f}%",
                self.body_style
            ))
            
            # Bounding box
            bbox = detection.get("box", [])
            if bbox:
                bbox_label = "Position" if language == "fr" else "Position"
                story.append(Paragraph(
                    f"<b>{bbox_label}:</b> ({bbox[0]}, {bbox[1]}) - ({bbox[2]}, {bbox[3]})",
                    self.body_style
                ))
            
            # Top-5 predictions
            top_5 = classification.get("top_5", [])
            if top_5 and len(top_5) > 1:
                top5_label = "Autres prédictions" if language == "fr" else "Other predictions"
                story.append(Paragraph(f"<b>{top5_label}:</b>", self.body_style))
                for pred in top_5[1:4]:  # Show top 2-4
                    pred_text = f"  • {pred.get('class_name', 'Unknown')} ({pred.get('confidence', 0) * 100:.1f}%)"
                    story.append(Paragraph(pred_text, self.metadata_style))
            
            story.append(Spacer(1, 0.3*cm))
        
        return story


