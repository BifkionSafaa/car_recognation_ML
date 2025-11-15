"""
Car specifications database engine for the chatbot
"""
import json
from pathlib import Path
from typing import Dict, Optional
from src.config import CAR_SPECS_DB
from src.logger import setup_logger

logger = setup_logger(__name__)

class CarSpecsEngine:
    """Retrieve and provide car specifications"""
    
    def __init__(self, specs_db_path: Path = CAR_SPECS_DB):
        self.specs_db = self._load_specs_db(specs_db_path)
    
    def _load_specs_db(self, path: Path) -> Dict:
        """Load car specifications database"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading specs database: {e}")
        
        return {}
    
    def get_specs(self, brand: str, model: str) -> Optional[Dict]:
        """
        Get specifications for a car
        
        Args:
            brand: Car brand
            model: Car model
        
        Returns:
            Specifications dictionary or None
        """
        brand = brand.strip().title()
        model = model.strip().title()
        
        if brand in self.specs_db and model in self.specs_db[brand]:
            return self.specs_db[brand][model]
        
        return None
    
    def format_specs(self, specs: Dict) -> str:
        """Format specifications for display"""
        if not specs:
            return "Specifications not available"
        
        lines = []
        for key, value in specs.items():
            formatted_key = key.replace("_", " ").title()
            lines.append(f"• {formatted_key}: {value}")
        
        return "\n".join(lines)
