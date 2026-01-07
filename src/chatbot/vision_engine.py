"""
Vision-based analysis engine for the chatbot
"""
import json
from pathlib import Path
from typing import Dict
from src.predict import PredictionPipeline
from src.logger import setup_logger

logger = setup_logger(__name__)

class VisionEngine:
    """Process and analyze images for chatbot"""
    
    def __init__(self):
        self.pipeline = PredictionPipeline()
    
    def analyze_image(self, image_path: Path, language: str = "fr") -> Dict:
        """
        Analyze image and return car information
        
        Args:
            image_path: Path to image file
            language: Language code ("fr" or "en")
        
        Returns:
            Analysis results dictionary
        """
        # Multilingual messages
        messages = {
            "fr": {
                "failed": "Échec de l'analyse de l'image",
                "no_cars": "Aucune voiture détectée dans l'image",
                "detected": "Voiture(s) détectée(s) dans l'image",
                "detected_count": "{count} voiture(s) détectée(s) dans l'image",
                "error": "Erreur lors de l'analyse de l'image",
                "unknown": "Inconnu"
            },
            "en": {
                "failed": "Failed to analyze image",
                "no_cars": "No cars detected in the image",
                "detected": "Car(s) detected in the image",
                "detected_count": "Detected {count} car(s) in the image",
                "error": "Error analyzing image",
                "unknown": "Unknown"
            }
        }
        msg = messages.get(language, messages["fr"])
        
        try:
            result = self.pipeline.predict_image(image_path)
            
            if not result["success"]:
                return {
                    "success": False,
                    "message": msg["failed"]
                }
            
            if not result["detections"]:
                return {
                    "success": True,
                    "message": msg["no_cars"],
                    "detections": []
                }
            
            # Format results for chatbot
            summary = []
            for i, detection in enumerate(result["detections"]):
                classification = detection.get("classification", {})
                summary.append({
                    "car_number": i + 1,
                    "brand": classification.get("brand", msg["unknown"]),
                    "model": classification.get("model", msg["unknown"]),
                    "confidence": classification.get("confidence", 0.0)
                })
            
            return {
                "success": True,
                "num_cars": len(summary),
                "cars": summary,
                "message": msg["detected_count"].format(count=len(summary))
            }
        
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            return {
                "success": False,
                "message": f"{msg['error']}: {str(e)}"
            }
