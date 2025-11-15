"""
Car recommendation engine for the chatbot
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from src.config import RECOMMENDATIONS_DB
from src.logger import setup_logger

logger = setup_logger(__name__)

class RecommendationEngine:
    """Provide car recommendations based on preferences"""
    
    def __init__(self, recommendations_path: Path = RECOMMENDATIONS_DB):
        self.recommendations = self._load_recommendations(recommendations_path)
    
    def _load_recommendations(self, path: Path) -> Dict:
        """Load recommendations database"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading recommendations: {e}")
        
        return {}
    
    def get_recommendation(self, category: str) -> Optional[Dict]:
        """
        Get car recommendation for a category
        
        Args:
            category: Recommendation category (e.g., 'fuel_efficiency', 'performance')
        
        Returns:
            Recommendation dictionary or None
        """
        category = category.lower().replace(" ", "_")
        return self.recommendations.get(category)
    
    def list_categories(self) -> List[str]:
        """List available recommendation categories"""
        return list(self.recommendations.keys())
    
    def format_recommendation(self, rec: Dict) -> str:
        """Format recommendation for display"""
        if not rec:
            return "No recommendations available"
        
        lines = [f"**{rec.get('title', 'Recommendation')}**"]
        
        vehicles = rec.get("vehicles", [])
        if vehicles:
            lines.append("Recommended vehicles:")
            for vehicle in vehicles:
                lines.append(f"  • {vehicle}")
        
        for key, value in rec.items():
            if key not in ["title", "vehicles"]:
                formatted_key = key.replace("_", " ").title()
                lines.append(f"{formatted_key}: {value}")
        
        return "\n".join(lines)
