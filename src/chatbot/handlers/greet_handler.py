"""
Handler for greeting intent
"""
from typing import Dict, Optional, Any
from pathlib import Path
from src.chatbot.base_handler import BaseIntentHandler


class GreetHandler(BaseIntentHandler):
    """Handle greeting messages"""
    
    def can_handle(self, intent: str, entities: Dict[str, list], 
                   user_message: str) -> bool:
        """Check if intent is greet"""
        return intent == "greet"
    
    def handle(self, intent: str, entities: Dict[str, list], 
               user_message: str, image_path: Optional[Path] = None) -> Dict[str, Any]:
        """Generate greeting response"""
        # Multilingual greeting responses
        responses = {
            "fr": "Bonjour ! Je suis là pour vous aider avec la reconnaissance de voitures et les informations automobiles. Vous pouvez uploader une image, poser des questions sur les spécifications, ou obtenir des conseils de maintenance !",
            "en": "Hello! I'm here to help you with car recognition and automotive information. You can upload an image, ask questions about specifications, or get maintenance advice!"
        }
        
        # Detect language from user message
        user_lower = user_message.lower()
        if any(word in user_lower for word in ["bonjour", "salut", "bonsoir", "coucou"]):
            response = responses["fr"]
        else:
            response = responses["en"]
        
        return {
            "response": response,
            "intent": "greet",
            "confidence": 1.0
        }










