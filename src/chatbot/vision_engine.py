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
    
    def analyze_image(self, image_path: Path) -> Dict:
        """
        Analyze image and return car information
        
        Args:
            image_path: Path to image file
        
        Returns:
            Analysis results dictionary
        """
        try:
            result = self.pipeline.predict_image(image_path)
            
            if not result["success"]:
                return {
                    "success": False,
                    "message": "Failed to analyze image"
                }
            
            if not result["detections"]:
                return {
                    "success": True,
                    "message": "No cars detected in the image",
                    "detections": []
                }
            
            # Format results for chatbot
            summary = []
            for i, detection in enumerate(result["detections"]):
                classification = detection.get("classification", {})
                summary.append({
                    "car_number": i + 1,
                    "brand": classification.get("brand", "Unknown"),
                    "model": classification.get("model", "Unknown"),
                    "confidence": classification.get("confidence", 0.0)
                })
            
            return {
                "success": True,
                "num_cars": len(summary),
                "cars": summary,
                "message": f"Detected {len(summary)} car(s) in the image"
            }
        
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            return {
                "success": False,
                "message": f"Error analyzing image: {str(e)}"
            }
