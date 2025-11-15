"""
Natural Language Processing engine for the chatbot
"""
import re
from typing import List, Dict, Tuple
from src.logger import setup_logger

logger = setup_logger(__name__)

class NLPEngine:
    """Natural Language Processing engine"""
    
    def __init__(self):
        self.entities = {
            "car_brands": ["toyota", "honda", "bmw", "audi", "mercedes", "ferrari", "porsche", 
                          "renault", "peugeot", "citroen", "opel", "volkswagen", "ford", 
                          "nissan", "hyundai", "kia", "mazda", "subaru", "tesla", "volvo"],
            "car_models": ["corolla", "civic", "model 3", "a4", "c-class", "f430", "911",
                          "clio", "megane", "308", "c3", "corsa", "golf", "focus"],
            "issues": ["battery", "oil", "brakes", "transmission", "engine", "suspension",
                      "batterie", "huile", "frein", "freins", "transmission", "moteur"]
        }
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        # Simple tokenization - remove punctuation and split
        text = re.sub(r'[^\w\s]', '', text.lower())
        return text.split()
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities from text (French and English)"""
        text_lower = text.lower()
        tokens = self.tokenize(text)
        entities = {
            "brands": [],
            "models": [],
            "issues": []
        }
        
        # Check for brands (can be in any case)
        for brand in self.entities["car_brands"]:
            if brand in text_lower:
                entities["brands"].append(brand.title())
        
        # Check for models
        for model in self.entities["car_models"]:
            if model in text_lower:
                entities["models"].append(model.title())
        
        # Check for issues (French and English)
        for issue in self.entities["issues"]:
            if issue in text_lower:
                entities["issues"].append(issue.title())
        
        return entities
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts using simple token matching"""
        tokens1 = set(self.tokenize(text1))
        tokens2 = set(self.tokenize(text2))
        
        if not tokens1 or not tokens2:
            return 0.0
        
        intersection = len(tokens1.intersection(tokens2))
        union = len(tokens1.union(tokens2))
        
        return intersection / union
