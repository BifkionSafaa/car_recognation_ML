"""
Intent detection for the chatbot
"""
import json
import re
from typing import Dict, Tuple
from pathlib import Path
from src.config import CHATBOT_KNOWLEDGE_BASE
from src.logger import setup_logger

logger = setup_logger(__name__)

class IntentDetector:
    """Detect user intent from text input"""
    
    def __init__(self, knowledge_base_path: Path = CHATBOT_KNOWLEDGE_BASE):
        self.knowledge_base = self._load_knowledge_base(knowledge_base_path)
    
    def _load_knowledge_base(self, path: Path) -> Dict:
        """Load knowledge base with intents and patterns"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading knowledge base: {e}")
        
        return {"intents": {}}
    
    def detect_intent(self, user_input: str) -> Tuple[str, float]:
        """
        Detect user intent from input (supports French and English)
        
        Args:
            user_input: User message text
        
        Returns:
            Tuple of (intent_name, confidence)
        """
        user_input_lower = user_input.lower()
        best_intent = "unknown"
        best_confidence = 0.0
        
        # French patterns for common intents
        french_patterns = {
            "greet": ["bonjour", "salut", "bonsoir", "bonne journée", "coucou", "hello", "hi", "hey"],
            "help": ["aide", "aider", "assistance", "support", "peux-tu m'aider", "comment", "help"],
            "repair_diagnosis": ["panne", "en panne", "tombe en panne", "problème", "réparation", 
                                "réparer", "casse", "ne marche pas", "ne démarre pas", "ne fonctionne pas",
                                "symptôme", "diagnostic", "panne de", "problème avec"],
            "car_specs": ["spécification", "caractéristique", "fiche technique", "modèle", "marque",
                         "specs", "specifications", "tell me about"],
            "recommendation": ["recommandation", "recommandez", "conseil", "meilleur", "meilleure",
                              "recommandation", "suggestion", "recommend"]
        }
        
        # Check French patterns first
        for intent_name, patterns in french_patterns.items():
            for pattern in patterns:
                if pattern in user_input_lower:
                    confidence = 0.9
                    if confidence > best_confidence:
                        best_intent = intent_name
                        best_confidence = confidence
                    break
        
        # Then check knowledge base patterns (English)
        if best_confidence < 0.8:
            for intent_name, intent_data in self.knowledge_base.get("intents", {}).items():
                for pattern in intent_data.get("patterns", []):
                    if pattern.lower() in user_input_lower or user_input_lower in pattern.lower():
                        confidence = 0.9 if pattern.lower() in user_input_lower else 0.7
                        if confidence > best_confidence:
                            best_intent = intent_name
                            best_confidence = confidence
        
        if best_confidence == 0.0:
            best_confidence = 0.5
        
        return best_intent, best_confidence
    
    def get_response_template(self, intent: str) -> str:
        """Get response template for detected intent (French and English)"""
        # French responses
        french_responses = {
            "greet": "Bonjour ! Je suis là pour vous aider avec la reconnaissance de voitures et les informations automobiles. Vous pouvez uploader une image, poser des questions sur les spécifications, ou obtenir des conseils de maintenance !",
            "help": "Je peux vous aider avec :\n• Détection et identification de voitures à partir d'images\n• Spécifications techniques des voitures\n• Diagnostics de réparation et maintenance\n• Recommandations de voitures",
            "repair_diagnosis": "Je peux vous aider à diagnostiquer le problème. Pouvez-vous me donner plus de détails sur les symptômes ? Par exemple : la voiture ne démarre pas, les freins grincent, etc.",
            "car_specs": "Je peux vous donner les spécifications d'une voiture. Quelle marque et quel modèle vous intéresse ?",
            "recommendation": "Je peux vous recommander des voitures selon vos besoins. Que recherchez-vous ? (économique, familiale, sportive, etc.)",
            "unknown": "Je ne suis pas sûr de comprendre. Pouvez-vous reformuler votre question ? Je peux vous aider avec les pannes, les spécifications de voitures, ou les recommandations."
        }
        
        if intent in french_responses:
            return french_responses[intent]
        
        # Fallback to knowledge base (English)
        intent_data = self.knowledge_base.get("intents", {}).get(intent, {})
        responses = intent_data.get("responses", ["Je ne suis pas sûr de comprendre. Pouvez-vous reformuler ?"])
        return responses[0] if responses else "Je ne suis pas sûr de comprendre. Pouvez-vous reformuler ?"
