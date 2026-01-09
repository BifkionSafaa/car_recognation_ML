"""
Base handler interface for modular chatbot architecture
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional, Any
from pathlib import Path


class BaseIntentHandler(ABC):
    """
    Abstract base class for intent handlers.
    Each intent (greet, car_specs, etc.) should have its own handler.
    """
    
    def __init__(self, context: Optional[Dict[str, Any]] = None):
        """
        Initialize handler with optional context
        
        Args:
            context: Conversation context (entities, previous messages, etc.)
        """
        self.context = context or {}
    
    @abstractmethod
    def can_handle(self, intent: str, entities: Dict[str, list], 
                   user_message: str) -> bool:
        """
        Check if this handler can process the given intent
        
        Args:
            intent: Detected intent name
            entities: Extracted entities (brands, models, etc.)
            user_message: Original user message
            
        Returns:
            True if this handler can process the intent
        """
        pass
    
    @abstractmethod
    def handle(self, intent: str, entities: Dict[str, list], 
               user_message: str, image_path: Optional[Path] = None) -> Dict[str, Any]:
        """
        Process the intent and generate response
        
        Args:
            intent: Detected intent name
            entities: Extracted entities
            user_message: Original user message
            image_path: Optional path to image file
            
        Returns:
            Response dictionary with 'response' and optional metadata
        """
        pass
    
    def get_required_entities(self) -> list:
        """
        Return list of required entity types for this handler
        Override if handler needs specific entities
        
        Returns:
            List of entity type names (e.g., ['brands', 'models'])
        """
        return []
    
    def validate_entities(self, entities: Dict[str, list]) -> bool:
        """
        Validate that required entities are present
        
        Args:
            entities: Extracted entities
            
        Returns:
            True if all required entities are present
        """
        required = self.get_required_entities()
        if not required:
            return True
        
        for entity_type in required:
            if entity_type not in entities or not entities[entity_type]:
                return False
        return True










