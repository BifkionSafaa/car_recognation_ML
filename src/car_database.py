"""
Car specifications database management
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from src.config import CAR_SPECS_DB, CAR_REPAIRS_DB, RECOMMENDATIONS_DB
from src.logger import setup_logger

logger = setup_logger(__name__)

class CarDatabase:
    """Comprehensive car specifications database"""
    
    def __init__(self):
        self.specs = self._load_json(CAR_SPECS_DB)
        self.repairs = self._load_json(CAR_REPAIRS_DB)
        self.recommendations = self._load_json(RECOMMENDATIONS_DB)
    
    def _load_json(self, path: Path) -> Dict:
        """Load JSON file safely"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading {path}: {e}")
        return {}
    
    def get_car_specs(self, brand: str, model: str) -> Optional[Dict]:
        """Get specifications for a car"""
        brand = brand.title()
        model = model.title()
        
        if brand in self.specs and model in self.specs[brand]:
            return self.specs[brand][model]
        return None
    
    def get_repair_info(self, issue_type: str) -> Optional[Dict]:
        """Get repair information"""
        issue_type = issue_type.lower()
        return self.repairs.get("common_issues", {}).get(issue_type)
    
    def get_all_brands(self) -> List[str]:
        """Get list of all brands"""
        return list(self.specs.keys())
    
    def get_models_for_brand(self, brand: str) -> List[str]:
        """Get models for a specific brand"""
        brand = brand.title()
        return list(self.specs.get(brand, {}).keys())
    
    def search_car(self, query: str) -> List[Dict]:
        """Search for cars by name"""
        query_lower = query.lower()
        results = []
        
        for brand, models in self.specs.items():
            if query_lower in brand.lower():
                for model in models.keys():
                    results.append({
                        "brand": brand,
                        "model": model,
                        "specs": models[model]
                    })
            else:
                for model in models.keys():
                    if query_lower in model.lower():
                        results.append({
                            "brand": brand,
                            "model": model,
                            "specs": models[model]
                        })
        
        return results
