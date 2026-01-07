"""
Handler for unknown/unrecognized intents - Intelligent clarification questions
"""
from typing import Dict, Optional, Any
from pathlib import Path
from src.chatbot.base_handler import BaseIntentHandler
from src.chatbot.nlp_patterns import NLPPatterns


class UnknownHandler(BaseIntentHandler):
    """Handle unknown or unrecognized intents with intelligent clarification questions"""
    
    def __init__(self, context: Optional[Dict[str, Any]] = None):
        super().__init__(context)
        self.nlp_patterns = NLPPatterns()
    
    def can_handle(self, intent: str, entities: Dict[str, list], 
                   user_message: str) -> bool:
        """Always return True - this is the fallback handler"""
        return True  # Always handle as fallback
    
    def handle(self, intent: str, entities: Dict[str, list], 
               user_message: str, image_path: Optional[Path] = None) -> Dict[str, Any]:
        """
        Generate intelligent clarification questions based on context
        Instead of generic responses, ask targeted questions to guide the user
        """
        language = self.nlp_patterns.detect_language(user_message)
        context = self.context or {}
        
        # Analyze what we know from the message and context
        has_brand = bool(entities.get("brands") or context.get("last_brand"))
        has_model = bool(entities.get("models") or context.get("last_model"))
        has_issue_keywords = self._has_repair_keywords(user_message)
        has_recommendation_keywords = self._has_recommendation_keywords(user_message)
        last_intent = context.get("last_intent")
        
        # Generate intelligent clarification question based on context
        response = self._generate_clarification_question(
            language, has_brand, has_model, has_issue_keywords, 
            has_recommendation_keywords, last_intent, entities, user_message
        )
        
        return {
            "response": response,
            "intent": "unknown",
            "confidence": 0.3,
            "needs_clarification": True
        }
    
    def _has_repair_keywords(self, message: str) -> bool:
        """Check if message contains repair/problem keywords"""
        repair_keywords = [
            "panne", "problème", "casse", "brisé", "réparation", "diagnostic",
            "ne marche pas", "ne démarre pas", "ne fonctionne pas",
            "problem", "broken", "repair", "won't start", "not working"
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in repair_keywords)
    
    def _has_recommendation_keywords(self, message: str) -> bool:
        """Check if message contains recommendation keywords"""
        rec_keywords = [
            "recommandation", "conseil", "suggestion", "quelle voiture",
            "meilleur", "cherche", "recherche", "besoin",
            "recommendation", "advice", "suggestion", "what car", "best", "looking for"
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in rec_keywords)
    
    def _generate_clarification_question(self, language: str, has_brand: bool, 
                                        has_model: bool, has_issue_keywords: bool,
                                        has_recommendation_keywords: bool, 
                                        last_intent: Optional[str],
                                        entities: Dict[str, list],
                                        user_message: str) -> str:
        """
        Generate intelligent clarification question based on context
        """
        if language == "fr":
            # Case 1: User mentioned a brand but intent is unclear
            if has_brand and not has_model:
                brand = entities.get("brands", [self.context.get("last_brand")])[0] if entities.get("brands") or self.context.get("last_brand") else None
                if brand:
                    return f"Je vois que vous mentionnez **{brand}**. Que souhaitez-vous savoir exactement ?\n\n" \
                           f"• Les spécifications d'un modèle {brand} ?\n" \
                           f"• Une recommandation de voiture {brand} ?\n" \
                           f"• Un diagnostic de panne pour votre {brand} ?\n\n" \
                           f"Pouvez-vous préciser votre demande ?"
            
            # Case 2: User mentioned repair keywords but no specific issue
            if has_issue_keywords:
                return "Je comprends que vous avez un problème avec votre voiture. Pour mieux vous aider, pouvez-vous me donner plus de détails ?\n\n" \
                       "Par exemple :\n" \
                       "• **Quelle est la marque et le modèle** de votre voiture ?\n" \
                       "• **Quels sont les symptômes** que vous observez ? (ex: ne démarre pas, fait du bruit, surchauffe, voyant allumé)\n" \
                       "• **Quand le problème a-t-il commencé** ?\n\n" \
                       "Avec ces informations, je pourrai vous donner un diagnostic plus précis."
            
            # Case 3: User mentioned recommendation keywords but no criteria
            if has_recommendation_keywords:
                return "Je peux vous aider à trouver la voiture qui vous convient ! Pour vous donner les meilleures recommandations, j'aurais besoin de quelques informations :\n\n" \
                       "• **Quel est votre budget** ? (ex: moins de 30000€)\n" \
                       "• **Quel type de voiture** recherchez-vous ? (familiale, sportive, économique, SUV, etc.)\n" \
                       "• **Quels sont vos critères importants** ? (consommation, puissance, nombre de places, etc.)\n\n" \
                       "Dites-moi ce qui vous intéresse le plus !"
            
            # Case 4: User mentioned a model but no brand
            if has_model and not has_brand:
                model = entities.get("models", [self.context.get("last_model")])[0] if entities.get("models") or self.context.get("last_model") else None
                if model:
                    return f"Je vois que vous mentionnez **{model}**, mais je ne sais pas de quelle marque il s'agit. " \
                           f"Pouvez-vous me préciser la marque ? (ex: Toyota {model}, BMW {model}, etc.)"
            
            # Case 5: Follow-up after a previous intent
            if last_intent == "car_specs":
                return "Souhaitez-vous :\n" \
                       "• Voir **d'autres modèles** de cette marque ?\n" \
                       "• Obtenir des **informations plus détaillées** sur ce modèle ?\n" \
                       "• Faire une **recommandation** basée sur ce modèle ?\n\n" \
                       "Que voulez-vous faire ensuite ?"
            
            if last_intent == "repair_diagnosis":
                return "Avez-vous d'autres questions sur ce problème, ou souhaitez-vous :\n" \
                       "• Obtenir des **spécifications** sur votre voiture ?\n" \
                       "• Recevoir des **recommandations** de réparation ?\n" \
                       "• Décrire un **autre problème** ?\n\n" \
                       "Comment puis-je vous aider ?"
            
            # Case 6: Generic but helpful response
            return "Je ne suis pas sûr de comprendre exactement ce que vous recherchez. Pouvez-vous me donner plus de précisions ?\n\n" \
                   "Je peux vous aider avec :\n" \
                   "• 🔧 **Diagnostic de pannes** : Décrivez le problème de votre voiture\n" \
                   "• 📋 **Spécifications** : Demandez des infos sur une marque/modèle (ex: \"Toyota Corolla\")\n" \
                   "• 🎯 **Recommandations** : Dites-moi vos critères (budget, type, etc.)\n" \
                   "• 🖼️ **Analyse d'images** : Uploadez une photo de voiture\n\n" \
                   "Qu'est-ce qui vous intéresse ?"
        
        else:  # English
            # Case 1: User mentioned a brand but intent is unclear
            if has_brand and not has_model:
                brand = entities.get("brands", [self.context.get("last_brand")])[0] if entities.get("brands") or self.context.get("last_brand") else None
                if brand:
                    return f"I see you mentioned **{brand}**. What would you like to know exactly?\n\n" \
                           f"• Specifications of a {brand} model?\n" \
                           f"• A {brand} car recommendation?\n" \
                           f"• A diagnostic for your {brand}?\n\n" \
                           f"Can you clarify your request?"
            
            # Case 2: User mentioned repair keywords but no specific issue
            if has_issue_keywords:
                return "I understand you have a problem with your car. To help you better, can you give me more details?\n\n" \
                       "For example:\n" \
                       "• **What is the make and model** of your car?\n" \
                       "• **What symptoms** are you observing? (e.g., won't start, makes noise, overheats, warning light)\n" \
                       "• **When did the problem start**?\n\n" \
                       "With this information, I can give you a more accurate diagnosis."
            
            # Case 3: User mentioned recommendation keywords but no criteria
            if has_recommendation_keywords:
                return "I can help you find the right car! To give you the best recommendations, I need some information:\n\n" \
                       "• **What is your budget**? (e.g., under $30,000)\n" \
                       "• **What type of car** are you looking for? (family, sporty, economical, SUV, etc.)\n" \
                       "• **What are your important criteria**? (fuel economy, power, number of seats, etc.)\n\n" \
                       "Tell me what interests you most!"
            
            # Case 4: User mentioned a model but no brand
            if has_model and not has_brand:
                model = entities.get("models", [self.context.get("last_model")])[0] if entities.get("models") or self.context.get("last_model") else None
                if model:
                    return f"I see you mentioned **{model}**, but I don't know which brand it is. " \
                           f"Can you specify the brand? (e.g., Toyota {model}, BMW {model}, etc.)"
            
            # Case 5: Follow-up after a previous intent
            if last_intent == "car_specs":
                return "Would you like to:\n" \
                       "• See **other models** from this brand?\n" \
                       "• Get **more detailed information** about this model?\n" \
                       "• Get a **recommendation** based on this model?\n\n" \
                       "What would you like to do next?"
            
            if last_intent == "repair_diagnosis":
                return "Do you have other questions about this problem, or would you like to:\n" \
                       "• Get **specifications** about your car?\n" \
                       "• Receive **repair recommendations**?\n" \
                       "• Describe **another problem**?\n\n" \
                       "How can I help you?"
            
            # Case 6: Generic but helpful response
            return "I'm not sure I understand exactly what you're looking for. Can you give me more details?\n\n" \
                   "I can help you with:\n" \
                   "• 🔧 **Problem diagnosis**: Describe your car's problem\n" \
                   "• 📋 **Specifications**: Ask for info on a make/model (e.g., \"Toyota Corolla\")\n" \
                   "• 🎯 **Recommendations**: Tell me your criteria (budget, type, etc.)\n" \
                   "• 🖼️ **Image analysis**: Upload a car photo\n\n" \
                   "What interests you?"

