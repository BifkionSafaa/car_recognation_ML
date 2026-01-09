"""
Conversation context management system for the chatbot
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
from src.logger import setup_logger

logger = setup_logger(__name__)


class ConversationContext:
    """
    Manages conversation context to maintain state across multiple messages
    """
    
    def __init__(self, max_history: int = 10):
        """
        Initialize conversation context
        
        Args:
            max_history: Maximum number of messages to keep in history
        """
        self.max_history = max_history
        self.context: Dict[str, Any] = {
            "session_id": None,
            "last_intent": None,
            "last_entities": {},
            "last_brand": None,
            "last_model": None,
            "last_category": None,
            "last_issue": None,
            "message_history": [],
            "conversation_state": "idle",  # idle, waiting_clarification, in_flow
            "pending_entities": {},  # Entities we're waiting for
            "conversation_start": datetime.now().isoformat(),
            "message_count": 0
        }
        logger.info("ConversationContext initialized")
    
    def update_from_message(self, intent: str, entities: Dict[str, list], 
                           user_message: str, bot_response: Optional[str] = None):
        """
        Update context from a new message
        
        Args:
            intent: Detected intent
            entities: Extracted entities
            user_message: User message
            bot_response: Optional bot response
        """
        # Update last intent and entities
        self.context["last_intent"] = intent
        self.context["last_entities"] = entities.copy()
        
        # Extract and store entities
        if entities.get("brands"):
            self.context["last_brand"] = entities["brands"][0]
        if entities.get("models"):
            self.context["last_model"] = entities["models"][0]
        if entities.get("issues"):
            self.context["last_issue"] = entities["issues"][0]
        
        # Add to message history
        message_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_message": user_message,
            "intent": intent,
            "entities": entities.copy(),
            "bot_response": bot_response
        }
        
        self.context["message_history"].append(message_entry)
        self.context["message_count"] += 1
        
        # Keep only last N messages
        if len(self.context["message_history"]) > self.max_history:
            self.context["message_history"].pop(0)
        
        logger.debug(f"Context updated: intent={intent}, entities={entities}")
    
    def get_last_entity(self, entity_type: str) -> Optional[str]:
        """
        Get last mentioned entity of a specific type
        
        Args:
            entity_type: Type of entity (brands, models, issues, etc.)
        
        Returns:
            Last mentioned entity value or None
        """
        # Check current entities first
        if self.context["last_entities"].get(entity_type):
            return self.context["last_entities"][entity_type][0]
        
        # Check message history
        for msg in reversed(self.context["message_history"]):
            if msg["entities"].get(entity_type):
                return msg["entities"][entity_type][0]
        
        return None
    
    def get_brand(self) -> Optional[str]:
        """Get last mentioned brand"""
        return self.context.get("last_brand") or self.get_last_entity("brands")
    
    def get_model(self) -> Optional[str]:
        """Get last mentioned model"""
        return self.context.get("last_model") or self.get_last_entity("models")
    
    def get_last_intent(self) -> Optional[str]:
        """Get last detected intent"""
        return self.context.get("last_intent")
    
    def set_conversation_state(self, state: str):
        """
        Set conversation state
        
        Args:
            state: New state (idle, waiting_clarification, in_flow)
        """
        self.context["conversation_state"] = state
        logger.debug(f"Conversation state changed to: {state}")
    
    def get_conversation_state(self) -> str:
        """Get current conversation state"""
        return self.context.get("conversation_state", "idle")
    
    def set_pending_entities(self, entities: Dict[str, Any]):
        """
        Set entities we're waiting for (for clarification)
        
        Args:
            entities: Dictionary of entity types we need
        """
        self.context["pending_entities"] = entities
        self.set_conversation_state("waiting_clarification")
    
    def get_pending_entities(self) -> Dict[str, Any]:
        """Get entities we're waiting for"""
        return self.context.get("pending_entities", {})
    
    def clear_pending_entities(self):
        """Clear pending entities"""
        self.context["pending_entities"] = {}
        if self.context["conversation_state"] == "waiting_clarification":
            self.set_conversation_state("idle")
    
    def has_context_for_intent(self, intent: str) -> bool:
        """
        Check if we have enough context to handle an intent
        
        Args:
            intent: Intent to check
        
        Returns:
            True if we have enough context
        """
        if intent == "car_specs":
            # Need at least a brand
            return self.get_brand() is not None
        elif intent == "repair_diagnosis":
            # Need at least an issue
            return self.get_last_entity("issues") is not None
        elif intent == "recommendation":
            # Can work without context
            return True
        return False
    
    def get_context_for_handler(self) -> Dict[str, Any]:
        """
        Get context dictionary for handlers
        
        Returns:
            Context dictionary
        """
        return {
            "last_intent": self.context.get("last_intent"),
            "last_brand": self.get_brand(),
            "last_model": self.get_model(),
            "last_category": self.context.get("last_category"),
            "last_issue": self.context.get("last_issue"),
            "conversation_state": self.get_conversation_state(),
            "pending_entities": self.get_pending_entities(),
            "message_count": self.context.get("message_count", 0),
            "recent_messages": self.get_recent_messages(3)  # Last 3 messages
        }
    
    def get_recent_messages(self, n: int = 3) -> List[Dict[str, Any]]:
        """
        Get recent messages from history
        
        Args:
            n: Number of messages to retrieve
        
        Returns:
            List of recent messages
        """
        return self.context["message_history"][-n:] if len(self.context["message_history"]) >= n else self.context["message_history"]
    
    def is_follow_up_question(self) -> bool:
        """
        Check if current message is a follow-up to previous conversation
        
        Returns:
            True if this seems like a follow-up
        """
        if not self.context["message_history"]:
            return False
        
        # Check if last intent was asking for clarification
        last_intent = self.get_last_intent()
        if last_intent and "clarification" in self.get_conversation_state():
            return True
        
        # Check if message is very short (likely a follow-up)
        last_message = self.context["message_history"][-1]["user_message"]
        if len(last_message.split()) <= 3:
            return True
        
        return False
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the conversation
        
        Returns:
            Summary dictionary
        """
        return {
            "message_count": self.context.get("message_count", 0),
            "last_intent": self.context.get("last_intent"),
            "last_brand": self.get_brand(),
            "last_model": self.get_model(),
            "conversation_state": self.get_conversation_state(),
            "session_duration": self._calculate_session_duration()
        }
    
    def _calculate_session_duration(self) -> Optional[float]:
        """Calculate session duration in seconds"""
        try:
            start = datetime.fromisoformat(self.context["conversation_start"])
            now = datetime.now()
            return (now - start).total_seconds()
        except:
            return None
    
    def clear(self):
        """Clear all context (start fresh conversation)"""
        self.__init__(max_history=self.max_history)
        logger.info("Conversation context cleared")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert context to dictionary"""
        return self.context.copy()
    
    def from_dict(self, context_dict: Dict[str, Any]):
        """
        Load context from dictionary
        
        Args:
            context_dict: Dictionary to load from
        """
        self.context.update(context_dict)
        logger.info("Conversation context loaded from dictionary")










