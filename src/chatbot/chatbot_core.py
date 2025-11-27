"""
Core chatbot implementation
"""
from typing import Dict, Optional
from pathlib import Path
from src.chatbot.intent_detector import IntentDetector
from src.chatbot.router import ChatbotRouter
from src.chatbot.vision_engine import VisionEngine
from src.chatbot.car_specs_engine import CarSpecsEngine
from src.chatbot.repair_engine import RepairEngine
from src.chatbot.recommendation_engine import RecommendationEngine
from src.logger import setup_logger
from app.database import DatabaseManager

logger = setup_logger(__name__)

class CarRecognitionChatbot:
    """Core chatbot for car recognition system"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        self.intent_detector = IntentDetector()
        self.router = ChatbotRouter()
        self.vision_engine = VisionEngine()
        self.specs_engine = CarSpecsEngine()
        self.repair_engine = RepairEngine()
        self.recommendation_engine = RecommendationEngine()
        self.db_manager = db_manager
        logger.info("CarRecognitionChatbot initialized")
    
    def process_message(self, user_message: str, image_path: Optional[Path] = None) -> Dict:
        """
        Process user message and generate response
        
        Args:
            user_message: User input text
            image_path: Optional path to image file
        
        Returns:
            Chatbot response dictionary
        """
        try:
            # Route message to determine intent
            routing = self.router.route_message(user_message)
            intent = routing["intent"]
            entities = routing["entities"]
            
            response = None
            
            # Handle different intents
            if intent == "greet":
                response = "Bonjour ! Je suis là pour vous aider avec la reconnaissance de voitures et les informations automobiles. Vous pouvez uploader une image, poser des questions sur les spécifications, ou obtenir des conseils de maintenance !"
            
            elif intent == "help":
                response = "Je peux vous aider avec :\n• Détection et identification de voitures à partir d'images\n• Spécifications techniques des voitures\n• Diagnostics de réparation et maintenance\n• Recommandations de voitures"
            
            elif intent == "image_analysis" and image_path:
                analysis = self.vision_engine.analyze_image(image_path)
                if analysis["success"]:
                    response = self._format_analysis(analysis)
                else:
                    response = analysis["message"]
            
            elif intent == "car_specs" and entities["brands"]:
                brand = entities["brands"][0]
                model = entities["models"][0] if entities["models"] else "Corolla"
                specs = self.specs_engine.get_specs(brand, model)
                response = self.specs_engine.format_specs(specs)
            
            elif intent == "repair_diagnosis":
                # Extract issues from French text
                issues = self._extract_issues_french(user_message)
                if not issues and entities["issues"]:
                    issues = entities["issues"]
                
                if issues:
                    diagnosis = self.repair_engine.diagnose_issue(issues)
                    response = self._format_diagnosis(diagnosis)
                else:
                    # Try to detect common French car problem phrases
                    if any(word in user_message.lower() for word in ["panne", "en panne", "tombe en panne", "ne démarre pas", "ne marche pas"]):
                        response = "Je comprends que vous avez un problème avec votre voiture. Pouvez-vous me donner plus de détails sur les symptômes ? Par exemple :\n• La voiture ne démarre pas\n• Les freins font du bruit\n• La voiture surchauffe\n• Des voyants s'allument\n\nAvec ces informations, je pourrai mieux vous aider !"
                    else:
                        response = "Je peux vous aider à diagnostiquer le problème. Pouvez-vous me décrire les symptômes que vous observez ? Par exemple : la voiture ne démarre pas, les freins grincent, un voyant s'allume, etc."
            
            elif intent == "recommendation":
                recs = self.recommendation_engine.list_categories()
                response = f"Je peux vous recommander des voitures dans ces catégories : {', '.join(recs)}. Que recherchez-vous exactement ?"
            
            else:
                # Get default response from intent detector
                response = self.intent_detector.get_response_template(intent)
            
            # Store in database if available
            # user_id = None si pas connecté
            user_id = getattr(self, "current_user_id", None)  # ou passer via process_message

            if self.db_manager:
                self.db_manager.insert_chat(
                user_id=user_id,  # IMPORTANT
                user_message=user_message,
                bot_response=response or "Pas de réponse",
                detected_intent=intent,
                detected_entities=entities
                )

            return {
                "success": True,
                "response": response or "Je ne suis pas sûr de comprendre. Pouvez-vous reformuler votre question ?",
                "intent": intent,
                "entities": entities
            }
        
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {
                "success": False,
                "response": f"An error occurred: {str(e)}",
                "intent": "error"
            }
    
    def _format_analysis(self, analysis: Dict) -> str:
        """Format image analysis results"""
        if analysis["num_cars"] == 0:
            return analysis["message"]
        
        lines = [analysis["message"]]
        for car in analysis.get("cars", []):
            lines.append(f"\nCar {car['car_number']}: {car['brand']} {car['model']} ({car['confidence']:.0%})")
        
        return "\n".join(lines)
    
    def _extract_issues_french(self, text: str) -> list:
        """Extract car issues from French text"""
        text_lower = text.lower()
        issues = []
        
        # French to English mapping for common issues
        issue_mapping = {
            "battery": ["batterie", "ne démarre pas", "démarreur", "démarrage"],
            "brake_pads": ["frein", "freins", "freinage", "grincement", "sifflement"],
            "oil_change": ["huile", "vidange", "moteur", "huile moteur"],
            "transmission": ["transmission", "boîte de vitesses", "vitesse", "embrayage"]
        }
        
        for issue_type, keywords in issue_mapping.items():
            if any(keyword in text_lower for keyword in keywords):
                issues.append(issue_type)
        
        return issues
    
    def _format_diagnosis(self, diagnosis: Dict) -> str:
        """Format diagnosis results (French)"""
        if not diagnosis["success"]:
            return diagnosis.get("message", "Je n'ai pas pu identifier le problème à partir des symptômes décrits. Pouvez-vous donner plus de détails ?")
        
        issue_type = diagnosis.get("issue", "problème")
        description = diagnosis.get("description", "Description non disponible")
        cost = diagnosis.get("estimated_cost", "Non disponible")
        diy = diagnosis.get("diy_possible", False)
        
        # Translate issue types to French
        issue_names = {
            "battery": "Problème de batterie",
            "brake_pads": "Plaquettes de frein",
            "oil_change": "Vidange d'huile",
            "transmission": "Problème de transmission"
        }
        
        issue_name = issue_names.get(issue_type, issue_type)
        
        lines = [
            f"🔧 **Diagnostic : {issue_name}**",
            f"\n📝 **Description :** {description}",
            f"💰 **Coût estimé :** {cost}€" if isinstance(cost, (int, float)) else f"💰 **Coût estimé :** {cost}",
            f"🔨 **Réparation possible soi-même :** {'Oui' if diy else 'Non'}",
            f"\n💡 **Conseil :** Si vous n'êtes pas sûr, consultez un mécanicien professionnel."
        ]
        
        return "\n".join(lines)
