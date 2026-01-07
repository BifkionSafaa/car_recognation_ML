"""
Handler for car recommendation intent
"""
from typing import Dict, Optional, Any
from pathlib import Path
from src.chatbot.base_handler import BaseIntentHandler
from src.chatbot.recommendation_engine import RecommendationEngine
from src.chatbot.nlp_patterns import NLPPatterns
from src.chatbot.criteria_extractor import CriteriaExtractor
from src.chatbot.semantic_understanding import SemanticUnderstanding
from src.logger import setup_logger

logger = setup_logger(__name__)


class RecommendationHandler(BaseIntentHandler):
    """Handle car recommendation requests"""
    
    def __init__(self, context: Optional[Dict[str, Any]] = None):
        super().__init__(context)
        self.recommendation_engine = RecommendationEngine()
        self.nlp_patterns = NLPPatterns()
        self.criteria_extractor = CriteriaExtractor()
        self.semantic_understanding = SemanticUnderstanding()
    
    def can_handle(self, intent: str, entities: Dict[str, list], 
                   user_message: str) -> bool:
        """Check if intent is recommendation"""
        return intent == "recommendation"
    
    def handle(self, intent: str, entities: Dict[str, list], 
               user_message: str, image_path: Optional[Path] = None) -> Dict[str, Any]:
        """Generate recommendation response with dynamic criteria matching"""
        # Detect language from user message
        language = self.nlp_patterns.detect_language(user_message)
        
        # Multilingual messages
        messages = {
            "fr": {
                "recommendations_title": "Voici mes recommandations pour une voiture {category} :\n\n",
                "list_categories": "Je peux vous recommander des voitures dans ces catégories : {categories}. Que recherchez-vous exactement ?",
                "dynamic_title": "🎯 Recommandations personnalisées basées sur vos critères :\n\n",
                "no_criteria": "Je peux vous aider à trouver la voiture idéale ! Pouvez-vous me donner plus de détails ? Par exemple :\n• Budget maximum\n• Consommation souhaitée\n• Type de voiture (familiale, sportive, etc.)\n• Nombre de places",
                "no_matches": "Aucune voiture trouvée correspondant exactement à vos critères. Essayez d'élargir vos critères (budget, consommation, etc.)",
                "category_names": {
                    "economique": "économique",
                    "familiale": "familiale",
                    "sportive": "sportive",
                    "ecologique": "écologique"
                }
            },
            "en": {
                "recommendations_title": "Here are my recommendations for a {category} car:\n\n",
                "list_categories": "I can recommend cars in these categories: {categories}. What exactly are you looking for?",
                "dynamic_title": "🎯 Personalized recommendations based on your criteria:\n\n",
                "no_criteria": "I can help you find the perfect car! Can you give me more details? For example:\n• Maximum budget\n• Desired fuel consumption\n• Car type (family, sporty, etc.)\n• Number of seats",
                "no_matches": "No cars found matching your exact criteria. Try broadening your criteria (budget, consumption, etc.)",
                "category_names": {
                    "economique": "economical",
                    "familiale": "family",
                    "sportive": "sporty",
                    "ecologique": "eco-friendly"
                }
            }
        }
        msg = messages[language]
        
        # Extract criteria from user message
        criteria = self.criteria_extractor.extract_criteria(user_message)
        
        # ✅ AMÉLIORÉ: Si un prix élevé est détecté (> 100000), comprendre que c'est luxe/performance
        if "max_price" in criteria:
            price = criteria["max_price"]
            if price > 100000:  # Prix élevé = voiture de luxe/performance
                if "use_cases" not in criteria:
                    criteria["use_cases"] = []
                if "luxury" not in criteria["use_cases"]:
                    criteria["use_cases"].append("luxury")
                if "performance" not in criteria["use_cases"]:
                    criteria["use_cases"].append("sport")
                logger.debug(f"High price detected ({price}), adding luxury/performance use cases")
        
        # If we have specific criteria (especially price), use dynamic matching
        if criteria and len(criteria) > 0:
            # Perform dynamic matching
            matches = self.recommendation_engine.match_cars_by_criteria(criteria, limit=10)
            
            if matches:
                # Format dynamic recommendations
                response = msg["dynamic_title"]
                response += self.recommendation_engine.format_dynamic_recommendations(matches, language)
                
                return {
                    "response": response,
                    "intent": "recommendation",
                    "confidence": 0.9,
                    "criteria_used": criteria,
                    "num_matches": len(matches)
                }
            else:
                return {
                    "response": msg["no_matches"],
                    "intent": "recommendation",
                    "confidence": 0.6,
                    "needs_clarification": True
                }
        
        # SEMANTIC UNDERSTANDING: Detect category using semantic similarity
        # Understands any formulation naturally, not just keywords
        matched_category, category_confidence = self.semantic_understanding.understands_category_request(user_message)
        
        # Fallback to category-based recommendations (backward compatibility)
        categories = self.recommendation_engine.list_categories()
        
        if matched_category and matched_category in categories:
            # Get static recommendations for this category
            recommendation = self.recommendation_engine.get_recommendation(matched_category)
            if recommendation:
                category_name = msg["category_names"].get(matched_category, matched_category)
                response = msg["recommendations_title"].format(category=category_name)
                
                # Extract vehicles from recommendation
                vehicles = recommendation.get("vehicles", [])
                if vehicles:
                    for i, vehicle in enumerate(vehicles[:5], 1):
                        if isinstance(vehicle, dict):
                            vehicle_name = f"{vehicle.get('brand', '')} {vehicle.get('model', '')}"
                            response += f"{i}. {vehicle_name}\n"
                        else:
                            response += f"{i}. {vehicle}\n"
                else:
                    # Fallback: use title if no vehicles list
                    title = recommendation.get("title", "")
                    if title:
                        response += f"• {title}\n"
                
                return {
                    "response": response,
                    "intent": "recommendation",
                    "confidence": 0.8,
                    "category": matched_category
                }
        
        # Default: ask for more details
        return {
            "response": msg["no_criteria"],
            "intent": "recommendation",
            "confidence": 0.7,
            "needs_clarification": True
        }

