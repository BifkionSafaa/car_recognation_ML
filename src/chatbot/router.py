"""
Message routing logic for the chatbot
"""
from typing import Dict
from src.chatbot.intent_detector import IntentDetector
from src.chatbot.nlp_engine import NLPEngine
from src.logger import setup_logger

logger = setup_logger(__name__)

class ChatbotRouter:
    """Route user messages to appropriate handlers"""
    
    def __init__(self):
        self.intent_detector = IntentDetector()
        self.nlp_engine = NLPEngine()
    
    def route_message(self, user_message: str) -> Dict:
        """
        Route user message to appropriate handler
        
        Args:
            user_message: User input text
        
        Returns:
            Routing information with intent and entities
        """
        # Detect intent
        intent, confidence = self.intent_detector.detect_intent(user_message)
        
        # Extract entities
        entities = self.nlp_engine.extract_entities(user_message)
        
        return {
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "message": user_message
        }
