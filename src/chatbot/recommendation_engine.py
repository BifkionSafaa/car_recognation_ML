"""
Car recommendation engine for the chatbot
"""
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from src.config import RECOMMENDATIONS_DB, CAR_SPECS_DB
from src.logger import setup_logger

logger = setup_logger(__name__)

class RecommendationEngine:
    """Provide car recommendations based on preferences"""
    
    def __init__(self, recommendations_path: Path = RECOMMENDATIONS_DB, specs_path: Path = CAR_SPECS_DB):
        self.recommendations = self._load_recommendations(recommendations_path)
        self.specs_db = self._load_specs_db(specs_path)
    
    def _load_recommendations(self, path: Path) -> Dict:
        """Load recommendations database"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading recommendations: {e}")
        
        return {}
    
    def _load_specs_db(self, path: Path) -> Dict:
        """Load car specifications database for dynamic matching"""
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading specs database: {e}")
        
        return {}
    
    def get_recommendation(self, category: str) -> Optional[Dict]:
        """
        Get car recommendation for a category (static from JSON)
        
        Args:
            category: Recommendation category (e.g., 'fuel_efficiency', 'performance')
        
        Returns:
            Recommendation dictionary or None
        """
        category = category.lower().replace(" ", "_")
        return self.recommendations.get(category)
    
    def match_cars_by_criteria(self, criteria: Dict, limit: int = 10) -> List[Dict]:
        """
        Match cars dynamically based on user criteria from car_specs.json
        
        Args:
            criteria: User criteria dictionary with:
                - max_price: Maximum price (optional)
                - min_price: Minimum price (optional)
                - min_mpg: Minimum MPG (optional)
                - min_horsepower: Minimum horsepower (optional)
                - category: Car category (optional)
                - min_seats: Minimum number of seats (optional)
                - use_cases: List of use cases (optional)
                - fuel_type: Fuel type (optional)
            limit: Maximum number of results to return
        
        Returns:
            List of matched cars with scores, sorted by score descending
        """
        if not self.specs_db:
            logger.warning("Specs database not loaded, cannot perform dynamic matching")
            return []
        
        matches = []
        
        # Iterate through all cars in specs database
        for brand, models in self.specs_db.items():
            for model, specs in models.items():
                # ✅ CORRIGÉ: Filtre strict pour use_cases
                # Si l'utilisateur demande un use_case spécifique, on ne garde QUE les voitures qui l'ont
                if "use_cases" in criteria and isinstance(criteria["use_cases"], list):
                    car_use_cases = [uc.lower() for uc in specs.get("use_cases", [])]
                    user_use_cases = [uc.lower() for uc in criteria["use_cases"]]
                    has_match = any(uc in car_uc for uc in user_use_cases for car_uc in car_use_cases)
                    if not has_match:
                        continue  # Skip cette voiture si elle n'a pas le use_case demandé
                
                # Calculate match score for this car
                score, match_details = self._calculate_match_score(specs, criteria)
                
                # ✅ CORRIGÉ: Seuil adaptatif selon les critères fournis
                # Si seulement use_cases ou category, seuil plus bas (0.1)
                # Si critères numériques (prix, MPG, etc.), seuil normal (0.3)
                has_numeric_criteria = any(key in criteria for key in ["max_price", "min_price", "min_mpg", "min_horsepower", "min_seats"])
                threshold = 0.1 if not has_numeric_criteria and (criteria.get("use_cases") or criteria.get("category")) else 0.3
                
                if score > threshold:  # Seuil adaptatif selon les critères
                    # Extract price from price_range if available
                    price = self._extract_price(specs)
                    
                    matches.append({
                        "brand": brand,
                        "model": model,
                        "score": score,
                        "price": price,
                        "mpg": specs.get("mpg") or specs.get("mpg_city") or specs.get("mpg_highway"),
                        "horsepower": specs.get("horsepower", 0),
                        "category": specs.get("category", ""),
                        "seats": specs.get("seats", 5),
                        "year": specs.get("year"),
                        "fuel_type": specs.get("fuel") or specs.get("engine", ""),
                        "use_cases": specs.get("use_cases", []),
                        "match_details": match_details,
                        "specs": specs  # Include full specs for detailed display
                    })
        
        # Sort by score descending
        matches.sort(key=lambda x: x["score"], reverse=True)
        
        return matches[:limit]
    
    def _calculate_match_score(self, specs: Dict, criteria: Dict) -> Tuple[float, Dict]:
        """
        Calculate dynamic match score for a car based on criteria
        
        Returns:
            Tuple of (score, match_details)
        """
        score = 0.0
        max_score = 1.0
        match_details = {}
        
        # 1. Budget/Price (40% weight)
        if "max_price" in criteria or "min_price" in criteria:
            price = self._extract_price(specs)
            if price:
                price_score = 0.0
                if "max_price" in criteria and price <= criteria["max_price"]:
                    # Bonus if well below max
                    ratio = price / criteria["max_price"]
                    price_score = 0.4 * (1.0 - (ratio - 0.5) * 0.5)  # Bonus for lower prices
                    match_details["budget"] = "✅ Dans le budget"
                elif "max_price" in criteria:
                    # Penalty if over budget
                    penalty = min((price - criteria["max_price"]) / criteria["max_price"], 0.4)
                    price_score = max(0.4 - penalty, 0.0)
                    match_details["budget"] = f"⚠️ {price - criteria['max_price']}€ au-dessus"
                else:
                    price_score = 0.4
                    match_details["budget"] = "✅ Prix disponible"
                
                if "min_price" in criteria and price >= criteria["min_price"]:
                    price_score = max(price_score, 0.2)  # Ensure minimum score if meets min
                
                score += price_score
        
        # 2. MPG/Consumption (30% weight)
        if "min_mpg" in criteria:
            mpg = specs.get("mpg") or specs.get("mpg_city") or specs.get("mpg_highway")
            if mpg:
                if mpg >= criteria["min_mpg"]:
                    # Bonus for exceeding minimum
                    bonus = min((mpg - criteria["min_mpg"]) / 50, 0.1)
                    mpg_score = 0.3 + bonus
                    match_details["mpg"] = f"✅ {mpg} MPG (excellent)"
                else:
                    # Penalty for not meeting minimum
                    ratio = mpg / criteria["min_mpg"]
                    mpg_score = 0.3 * ratio
                    match_details["mpg"] = f"⚠️ {mpg} MPG (minimum: {criteria['min_mpg']})"
                score += mpg_score
        
        # 3. Category (20% weight)
        if "category" in criteria:
            car_category = specs.get("category", "").lower()
            user_category = criteria["category"].lower()
            if user_category in car_category or car_category in user_category:
                score += 0.2
                match_details["category"] = f"✅ {car_category}"
            else:
                match_details["category"] = f"⚠️ {car_category} (recherché: {user_category})"
        
        # 4. Horsepower (10% weight)
        if "min_horsepower" in criteria:
            hp = specs.get("horsepower", 0)
            if hp >= criteria["min_horsepower"]:
                score += 0.1
                match_details["horsepower"] = f"✅ {hp} CV"
            elif hp > 0:
                ratio = hp / criteria["min_horsepower"]
                score += 0.1 * ratio
                match_details["horsepower"] = f"⚠️ {hp} CV (minimum: {criteria['min_horsepower']})"
        
        # 5. Seats (5% weight)
        if "min_seats" in criteria:
            seats = specs.get("seats", 5)
            if seats >= criteria["min_seats"]:
                score += 0.05
                match_details["seats"] = f"✅ {seats} places"
            else:
                match_details["seats"] = f"⚠️ {seats} places (minimum: {criteria['min_seats']})"
        
        # 6. Use cases (10% weight, mais peut être le seul critère)
        if "use_cases" in criteria and isinstance(criteria["use_cases"], list):
            car_use_cases = [uc.lower() for uc in specs.get("use_cases", [])]
            user_use_cases = [uc.lower() for uc in criteria["use_cases"]]
            matches = sum(1 for uc in user_use_cases if any(uc in car_uc for car_uc in car_use_cases))
            if matches > 0:
                use_case_score = (matches / len(user_use_cases)) * 0.1
                score += use_case_score
                match_details["use_cases"] = f"✅ {matches}/{len(user_use_cases)} correspondances"
            # ✅ CORRIGÉ: Si use_cases est le seul critère, garantir un score minimum
            if len(criteria) == 1 and "use_cases" in criteria:
                score = max(score, 0.15)  # Score minimum pour use_cases seul
        
        # 7. Fuel type (5% weight)
        if "fuel_type" in criteria:
            car_fuel = (specs.get("fuel") or specs.get("engine", "")).lower()
            user_fuel = criteria["fuel_type"].lower()
            if user_fuel in car_fuel or car_fuel in user_fuel:
                score += 0.05
                match_details["fuel_type"] = f"✅ {car_fuel}"
        
        # Normalize score to 0.0-1.0
        score = min(score, max_score)
        
        return score, match_details
    
    def _extract_price(self, specs: Dict) -> Optional[float]:
        """Extract numeric price from specs (from price_range or price field)"""
        # Try price_range first (e.g., "20000-25000")
        price_range = specs.get("price_range", "")
        if price_range:
            # Extract average or max from range
            numbers = re.findall(r'\d+', price_range)
            if numbers:
                prices = [float(n) for n in numbers]
                return sum(prices) / len(prices)  # Average price
        
        # Try direct price field
        price = specs.get("price")
        if price:
            return float(price)
        
        return None
    
    def list_categories(self) -> List[str]:
        """List available recommendation categories"""
        return list(self.recommendations.keys())
    
    def format_recommendation(self, rec: Dict, language: str = "fr") -> str:
        """
        Format recommendation for display in the specified language
        
        Args:
            rec: Recommendation dictionary
            language: Language code ("fr" or "en")
        
        Returns:
            Formatted recommendation string
        """
        if not rec:
            if language == "en":
                return "No recommendations available"
            return "Aucune recommandation disponible"
        
        # Multilingual messages
        messages = {
            "fr": {
                "recommended_vehicles": "Véhicules recommandés :"
            },
            "en": {
                "recommended_vehicles": "Recommended vehicles:"
            }
        }
        msg = messages.get(language, messages["fr"])
        
        title = rec.get('title', 'Recommendation' if language == "en" else 'Recommandation')
        lines = [f"**{title}**"]
        
        vehicles = rec.get("vehicles", [])
        if vehicles:
            lines.append(msg["recommended_vehicles"])
            for vehicle in vehicles:
                lines.append(f"  • {vehicle}")
        
        for key, value in rec.items():
            if key not in ["title", "vehicles"]:
                formatted_key = key.replace("_", " ").title()
                lines.append(f"{formatted_key}: {value}")
        
        return "\n".join(lines)
    
    def format_dynamic_recommendations(self, matches: List[Dict], language: str = "fr") -> str:
        """
        Format dynamic recommendations with scores for display
        
        Args:
            matches: List of matched cars with scores
            language: Language code ("fr" or "en")
        
        Returns:
            Formatted recommendations string
        """
        if not matches:
            if language == "en":
                return "No cars found matching your criteria."
            return "Aucune voiture trouvée correspondant à vos critères."
        
        messages = {
            "fr": {
                "title": "🎯 Recommandations personnalisées (triées par pertinence) :\n\n",
                "score": "Score",
                "price": "Prix",
                "mpg": "Consommation",
                "horsepower": "Puissance",
                "category": "Catégorie"
            },
            "en": {
                "title": "🎯 Personalized recommendations (sorted by relevance) :\n\n",
                "score": "Score",
                "price": "Price",
                "mpg": "MPG",
                "horsepower": "Horsepower",
                "category": "Category"
            }
        }
        msg = messages.get(language, messages["fr"])
        
        lines = [msg["title"]]
        
        for i, match in enumerate(matches[:10], 1):  # Top 10
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            
            brand = match["brand"]
            model = match["model"]
            # ✅ CORRIGÉ: Ne pas afficher le score (trop technique pour l'utilisateur)
            # score = match["score"]
            
            lines.append(f"{medal} **{brand} {model}**")
            
            # Add key details
            details = []
            if match.get("price"):
                details.append(f"{msg['price']}: {match['price']:.0f}€")
            if match.get("mpg"):
                details.append(f"{msg['mpg']}: {match['mpg']} MPG")
            if match.get("horsepower"):
                details.append(f"{msg['horsepower']}: {match['horsepower']} CV")
            if match.get("category"):
                details.append(f"{msg['category']}: {match['category']}")
            
            if details:
                lines.append(f"   • {' • '.join(details)}")
            
            lines.append("")  # Empty line between cars
        
        return "\n".join(lines)
