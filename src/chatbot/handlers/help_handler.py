"""
Handler for help intent
"""
from typing import Dict, Optional, Any
from pathlib import Path
from src.chatbot.base_handler import BaseIntentHandler


class HelpHandler(BaseIntentHandler):
    """Handle help requests"""
    
    def can_handle(self, intent: str, entities: Dict[str, list], 
                   user_message: str) -> bool:
        """Check if intent is help"""
        return intent == "help"
    
    def handle(self, intent: str, entities: Dict[str, list], 
               user_message: str, image_path: Optional[Path] = None) -> Dict[str, Any]:
        """Generate help response"""
        # Multilingual help responses
        responses = {
            "fr": """Je peux vous aider avec :
• Détection et identification de voitures à partir d'images
• Spécifications techniques des voitures
• Diagnostics de réparation et maintenance
• Recommandations de voitures

Posez-moi une question ou uploadez une image pour commencer !""",
            "en": """I can help you with:
• Car detection and identification from images
• Technical specifications of cars
• Repair and maintenance diagnostics
• Car recommendations

Ask me a question or upload an image to get started!"""
        }
        
        # Detect language
        user_lower = user_message.lower()
        if any(word in user_lower for word in ["aide", "aider", "assistance", "comment"]):
            response = responses["fr"]
        else:
            response = responses["en"]
        
        return {
            "response": response,
            "intent": "help",
            "confidence": 1.0
        }










