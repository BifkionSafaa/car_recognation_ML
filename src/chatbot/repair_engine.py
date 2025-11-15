"""
Repair and maintenance recommendation engine for the chatbot
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from src.config import CAR_REPAIRS_DB
from src.logger import setup_logger

logger = setup_logger(__name__)

class RepairEngine:
    """Provide repair and maintenance recommendations"""
    
    def __init__(self, repairs_db_path: Path = CAR_REPAIRS_DB):
        self.repairs_db = self._load_repairs_db(repairs_db_path)
    
    def _load_repairs_db(self, path: Path) -> Dict:
        """Load repairs and maintenance database"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading repairs database: {e}")
        
        return {"common_issues": {}}
    
    def diagnose_issue(self, symptoms: List[str]) -> Dict:
        """
        Diagnose car issue based on symptoms
        
        Args:
            symptoms: List of symptoms
        
        Returns:
            Diagnosis and repair recommendations
        """
        symptoms_lower = [s.lower() for s in symptoms]
        matches = {}
        
        for issue_type, issue_data in self.repairs_db.get("common_issues", {}).items():
            issue_symptoms = [s.lower() for s in issue_data.get("symptoms", [])]
            matching_symptoms = sum(1 for s in symptoms_lower if s in issue_symptoms)
            
            if matching_symptoms > 0:
                matches[issue_type] = {
                    "match_count": matching_symptoms,
                    "data": issue_data
                }
        
        if not matches:
            return {
                "success": False,
                "message": "Je n'ai pas pu identifier le problème à partir des symptômes décrits. Pouvez-vous donner plus de détails sur ce qui ne fonctionne pas ?"
            }
        
        best_match = max(matches.items(), key=lambda x: x[1]["match_count"])
        issue_type, match_data = best_match
        
        # French descriptions
        french_descriptions = {
            "battery": "Votre batterie est probablement déchargée ou défectueuse. Cela peut être causé par des phares laissés allumés, un alternateur défectueux, ou une batterie vieillissante.",
            "brake_pads": "Vos plaquettes de frein sont probablement usées. C'est normal après plusieurs milliers de kilomètres. Il est important de les remplacer pour votre sécurité.",
            "oil_change": "Il est temps de faire une vidange d'huile. L'huile moteur doit être changée régulièrement pour maintenir le moteur en bon état.",
            "transmission": "Il y a un problème avec votre transmission. Cela peut être grave et nécessite l'attention d'un professionnel."
        }
        
        description = french_descriptions.get(issue_type, match_data["data"].get("description", ""))
        
        return {
            "success": True,
            "issue": issue_type,
            "description": description,
            "estimated_cost": match_data["data"].get("estimated_cost", "Non disponible"),
            "diy_possible": match_data["data"].get("diy_possible", False),
            "message": f"D'après vos symptômes, il s'agit probablement d'un problème de {issue_type}."
        }
