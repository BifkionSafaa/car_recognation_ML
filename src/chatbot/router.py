"""
Message routing logic for the chatbot - Modular architecture
"""
from typing import Dict, Optional, Any, List
from pathlib import Path
from src.chatbot.intent_detector import IntentDetector
from src.chatbot.nlp_engine import NLPEngine
from src.chatbot.base_handler import BaseIntentHandler
from src.chatbot.handlers import (
    GreetHandler,
    HelpHandler,
    CarSpecsHandler,
    RepairHandler,
    RecommendationHandler,
    ImageAnalysisHandler,
    UnknownHandler
)
from src.logger import setup_logger

logger = setup_logger(__name__)

class ChatbotRouter:
    """Route user messages to appropriate handlers - Modular architecture"""
    
    def __init__(self, context: Optional[Dict[str, Any]] = None):
        """
        Initialize router with handlers
        
        Args:
            context: Conversation context (optional)
        """
        self.intent_detector = IntentDetector()
        self.nlp_engine = NLPEngine()
        self.context = context or {}
        
        # Register all handlers (order matters - UnknownHandler should be last)
        self.handlers: List[BaseIntentHandler] = [
            GreetHandler(context),
            HelpHandler(context),
            CarSpecsHandler(context),
            RepairHandler(context),
            RecommendationHandler(context),
            ImageAnalysisHandler(context),
            UnknownHandler(context)  # Fallback handler - always last
        ]
    
    def route_message(self, user_message: str) -> Dict:
        """
        Route user message to appropriate handler
        
        Args:
            user_message: User input text
        
        Returns:
            Routing information with intent, entities, and handler
        """
        # Detect intent
        intent, confidence = self.intent_detector.detect_intent(user_message)
        
        # Extract entities
        entities = self.nlp_engine.extract_entities(user_message)
        
        # CONTEXT-BASED INTENT INFERENCE (aggressive context usage)
        # If intent is unknown but we have context, use it intelligently
        # Also check if entities contain a brand (even if intent is unknown)
        has_brand_in_message = bool(entities.get("brands"))
        
        if intent == "unknown" and (self.context or has_brand_in_message):
            last_brand = self.context.get("last_brand")
            last_model = self.context.get("last_model")
            last_intent = self.context.get("last_intent")
            
            # If user mentions a brand in current message, likely asking about that brand
            if has_brand_in_message:
                logger.info(f"Context inference: Brand '{entities['brands'][0]}' mentioned but intent unknown -> inferring car_specs")
                intent = "car_specs"
                confidence = 0.75
            
            # If we have a brand/model in context, this is likely a follow-up question
            elif last_brand or last_model:
                # Check if user mentions a model (even if not explicitly detected)
                user_lower = user_message.lower()
                
                # If user mentions a model name, infer car_specs
                if entities.get("models"):
                    logger.info(f"Context inference: Found model '{entities['models']}' with context brand='{last_brand}' -> inferring car_specs")
                    intent = "car_specs"
                    confidence = 0.8
                    if not entities.get("brands") and last_brand:
                        entities["brands"] = [last_brand]
                
                # If last intent was car_specs and user asks a follow-up, infer car_specs
                elif last_intent == "car_specs":
                    logger.info(f"Context inference: Last intent was car_specs, user message seems like follow-up -> inferring car_specs")
                    intent = "car_specs"
                    confidence = 0.75
                    if not entities.get("brands") and last_brand:
                        entities["brands"] = [last_brand]
                    if not entities.get("models") and last_model:
                        entities["models"] = [last_model]
                
                # If message is short and we have context, likely asking about the same thing
                elif len(user_message.split()) <= 5:  # Short message = likely follow-up
                    logger.info(f"Context inference: Short message with context -> inferring same intent as context")
                    if last_intent and last_intent != "greet" and last_intent != "help":
                        intent = last_intent
                        confidence = 0.7
                        # Add context entities
                        if not entities.get("brands") and last_brand:
                            entities["brands"] = [last_brand]
                        if not entities.get("models") and last_model:
                            entities["models"] = [last_model]
                    else:
                        # Default to car_specs if we have brand/model context
                        intent = "car_specs"
                        confidence = 0.7
                        if not entities.get("brands") and last_brand:
                            entities["brands"] = [last_brand]
                        if not entities.get("models") and last_model:
                            entities["models"] = [last_model]
        
        # Find appropriate handler
        handler = self._find_handler(intent, entities, user_message)
        
        return {
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "message": user_message,
            "handler": handler  # Include handler in routing result
        }
    
    def _find_handler(self, intent: str, entities: Dict[str, list], 
                     user_message: str) -> BaseIntentHandler:
        """
        Find the appropriate handler for the intent
        
        Args:
            intent: Detected intent
            entities: Extracted entities
            user_message: Original user message
        
        Returns:
            Appropriate handler instance
        """
        # Try to find a handler that can handle this intent
        for handler in self.handlers:
            if handler.can_handle(intent, entities, user_message):
                logger.debug(f"Found handler: {handler.__class__.__name__} for intent: {intent}")
                return handler
        
        # Fallback to UnknownHandler (should always be available)
        logger.warning(f"No handler found for intent: {intent}, using UnknownHandler")
        return self.handlers[-1]  # UnknownHandler is always last
    
    def register_handler(self, handler: BaseIntentHandler, position: Optional[int] = None):
        """
        Register a new handler (for extensibility)
        
        Args:
            handler: Handler instance to register
            position: Optional position in handler list (None = before UnknownHandler)
        """
        if position is None:
            # Insert before UnknownHandler (last handler)
            self.handlers.insert(-1, handler)
        else:
            self.handlers.insert(position, handler)
        logger.info(f"Registered new handler: {handler.__class__.__name__}")
    
    def update_context(self, context: Dict[str, Any]):
        """
        Update conversation context for all handlers
        
        Args:
            context: New context dictionary
        """
        self.context.update(context)
        # Update context for all handlers
        for handler in self.handlers:
            handler.context = self.context
