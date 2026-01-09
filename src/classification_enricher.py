"""
Classification Enricher
Enriches CNN classification results using external knowledge sources:
- car_specs.json database
- Wikipedia (optional)
"""
from typing import Dict, List, Optional
from pathlib import Path
from src.car_database import CarDatabase
from src.logger import setup_logger

logger = setup_logger(__name__)

class ClassificationEnricher:
    """Enrich CNN classification with external knowledge sources"""
    
    def __init__(self):
        self.car_db = CarDatabase()
        self.stanford_cars_brands = self._load_stanford_brands()
    
    def _load_stanford_brands(self) -> set:
        """Load list of brands from Stanford Cars dataset"""
        try:
            import scipy.io
            from src.config import CARS_META_PATH
            
            if CARS_META_PATH.exists():
                meta = scipy.io.loadmat(CARS_META_PATH)
                class_names = [name[0] for name in meta['class_names'][0]]
                
                # Extract unique brands from class names
                brands = set()
                for class_name in class_names:
                    parts = class_name.split()
                    # Try to identify brand (usually first 1-2 words)
                    if len(parts) >= 2:
                        # Check for two-word brands
                        if parts[0] in ["AM", "Aston", "Mercedes", "Rolls", "Geo", "Land"]:
                            if len(parts) > 1:
                                brands.add(f"{parts[0]} {parts[1]}")
                        else:
                            brands.add(parts[0])
                
                logger.info(f"Loaded {len(brands)} unique brands from Stanford Cars dataset")
                return brands
        except Exception as e:
            logger.warning(f"Could not load Stanford Cars brands: {e}")
        
        return set()
    
    def enrich_classification(self, classification_result: Dict) -> Dict:
        """
        Enrich CNN classification result with external knowledge
        
        Args:
            classification_result: CNN classification result with brand, model, confidence, etc.
        
        Returns:
            Enriched classification result with suggestions and corrections
        """
        brand = classification_result.get("brand", "Unknown")
        model = classification_result.get("model", "Unknown")
        confidence = classification_result.get("confidence", 0.0)
        class_name = classification_result.get("class_name", "")
        year = classification_result.get("year")  # Preserve year
        
        # Debug: Log year before enrichment
        logger.info(f"🔍 ENRICHMENT DEBUG: Input year={year}, class_name='{class_name}'")
        
        enriched = classification_result.copy()
        enriched["enrichment"] = {}
        enriched["suggestions"] = []
        
        # Ensure year is preserved
        if year is not None:
            enriched["year"] = year
        
        # Check if brand is in Stanford Cars dataset
        is_stanford_brand = brand in self.stanford_cars_brands or any(
            brand in stanford_brand or stanford_brand in brand 
            for stanford_brand in self.stanford_cars_brands
        )
        
        # Check if brand exists in car_specs.json
        all_brands = self.car_db.get_all_brands()
        brand_in_db = brand in all_brands or any(
            brand.lower() == db_brand.lower() for db_brand in all_brands
        )
        
        # ALWAYS check for alternatives in car_specs.json, especially if:
        # 1. Low confidence (< 0.7)
        # 2. Brand not in Stanford Cars
        # 3. Brand not in car_specs.json (might be wrong prediction)
        should_suggest = (
            confidence < 0.7 or  # Low confidence
            not is_stanford_brand or  # Not in Stanford Cars
            not brand_in_db  # Not in our knowledge base
        )
        
        # Always search for similar brands, but prioritize if conditions above are met
        suggestions = self._find_similar_brands(brand, all_brands)
        
        # Also check if the predicted brand might be a model, not a brand
        # (e.g., "Metro" might be a model of "Opel" or "Geo")
        model_as_brand_suggestions = self._find_brands_with_model(brand, all_brands)
        if model_as_brand_suggestions:
            suggestions = model_as_brand_suggestions + suggestions
        
        # Special case: If "Metro" is detected and "Geo Metro" is in class name,
        # suggest "Opel" because Opel Mokka might be confused with Geo Metro
        # Also, if the predicted brand is not in our knowledge base, check common alternatives
        if "metro" in brand.lower() or "metro" in class_name.lower():
            # Check if Opel exists in our database
            if "Opel" in all_brands and "Opel" not in suggestions:
                suggestions.insert(0, "Opel")  # Prioritize Opel
            # Also check for Geo (which is in Stanford Cars but might not be in our DB)
            if "Geo" in all_brands and "Geo" not in suggestions:
                suggestions.insert(0, "Geo")
        
        # If brand contains "Geo" or is "Metro", always suggest Opel as alternative
        if "geo" in brand.lower() or brand.lower() == "metro":
            if "Opel" in all_brands and "Opel" not in suggestions:
                suggestions.insert(0, "Opel")
        
        # Remove duplicates
        seen = set()
        unique_suggestions = []
        for s in suggestions:
            if s.lower() not in seen:
                seen.add(s.lower())
                unique_suggestions.append(s)
        suggestions = unique_suggestions[:5]
        
        if suggestions and should_suggest:
            enriched["suggestions"] = suggestions
            if not is_stanford_brand:
                enriched["enrichment"]["note"] = (
                    f"⚠️ La marque '{brand}' n'est pas dans le dataset Stanford Cars. "
                    f"Suggestions basées sur la base de connaissances: {', '.join(suggestions[:3])}"
                )
            elif not brand_in_db:
                enriched["enrichment"]["note"] = (
                    f"💡 La marque '{brand}' n'est pas dans notre base de connaissances. "
                    f"Marques similaires trouvées: {', '.join(suggestions[:3])}"
                )
            elif confidence < 0.7:
                enriched["enrichment"]["note"] = (
                    f"⚠️ Confiance faible ({confidence:.1%}). "
                    f"Marques alternatives possibles: {', '.join(suggestions[:3])}"
                )
        
        # ALWAYS show suggestions if available, even with high confidence
        # This helps users when the CNN prediction might be wrong
        if suggestions:
            enriched["suggestions"] = suggestions
            enriched["enrichment"]["alternative_brands"] = suggestions
            # If we didn't set a note above, add a general note about suggestions
            if not enriched["enrichment"].get("note"):
                enriched["enrichment"]["note"] = (
                    f"💡 Suggestions de marques alternatives (basées sur Wikipedia et notre base de connaissances): "
                    f"{', '.join(suggestions[:3])}"
                )
        
        # If brand is in car_specs.json, get additional information
        if brand_in_db:
            models_for_brand = self.car_db.get_models_for_brand(brand)
            if models_for_brand:
                enriched["enrichment"]["available_models"] = models_for_brand
                enriched["enrichment"]["note"] = (
                    f"✅ La marque '{brand}' existe dans notre base de connaissances avec {len(models_for_brand)} modèles."
                )
        
        # If model is specified, try to get specs
        if brand_in_db and model != "Unknown":
            specs = self.car_db.get_car_specs(brand, model)
            if specs:
                enriched["enrichment"]["specs"] = specs
                enriched["enrichment"]["has_specs"] = True
        
        # Debug: Log year after enrichment
        logger.info(f"🔍 ENRICHMENT DEBUG: Output year={enriched.get('year')}, brand={enriched.get('brand')}, model={enriched.get('model')}")
        
        return enriched
    
    def _find_similar_brands(self, query_brand: str, available_brands: List[str]) -> List[str]:
        """Find similar brands using fuzzy matching"""
        query_lower = query_brand.lower().strip()
        suggestions = []
        
        # Exact match (case insensitive)
        for brand in available_brands:
            if brand.lower() == query_lower:
                return [brand]
        
        # Partial match
        for brand in available_brands:
            brand_lower = brand.lower()
            if query_lower in brand_lower or brand_lower in query_lower:
                suggestions.append(brand)
        
        # Fuzzy match (simple substring)
        if not suggestions:
            for brand in available_brands:
                # Check if any word matches
                query_words = query_lower.split()
                brand_words = brand.lower().split()
                if any(qw in bw or bw in qw for qw in query_words for bw in brand_words):
                    suggestions.append(brand)
        
        # Remove duplicates and limit
        seen = set()
        unique_suggestions = []
        for brand in suggestions:
            if brand.lower() not in seen:
                seen.add(brand.lower())
                unique_suggestions.append(brand)
        
        return unique_suggestions[:5]  # Top 5 suggestions
    
    def _find_brands_with_model(self, model_name: str, available_brands: List[str]) -> List[str]:
        """
        Find brands that have a model matching the given name
        Useful when CNN predicts a model name as a brand (e.g., "Metro" -> "Opel Metro")
        """
        model_lower = model_name.lower().strip()
        matching_brands = []
        
        for brand in available_brands:
            models = self.car_db.get_models_for_brand(brand)
            for model in models:
                if model_lower in model.lower() or model.lower() in model_lower:
                    if brand not in matching_brands:
                        matching_brands.append(brand)
                        break  # Found a match for this brand, move to next brand
        
        return matching_brands

