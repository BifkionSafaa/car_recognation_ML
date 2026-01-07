"""
Script to enrich car_recommendations.json using data from car_specs.json
Creates comprehensive recommendations based on actual car specifications
"""
import json
from pathlib import Path
from typing import Dict, List

PROJECT_ROOT = Path(__file__).parent.parent
SPECS_PATH = PROJECT_ROOT / "data" / "external" / "car_specs.json"
RECOMMENDATIONS_PATH = PROJECT_ROOT / "data" / "external" / "car_recommendations.json"

def analyze_cars_for_category(specs_data: Dict, criteria: Dict) -> List[Dict]:
    """
    Analyze cars from specs_data and find matches for a category
    
    Args:
        specs_data: Full car specs data
        criteria: Category criteria (min_mpg, max_price, min_seats, etc.)
    
    Returns:
        List of matching cars with match scores
    """
    matches = []
    
    for brand, models in specs_data.items():
        for model, specs in models.items():
            score = 0
            match_reasons = []
            
            # Check MPG criteria
            if "min_mpg" in criteria:
                mpg = specs.get("mpg") or specs.get("mpg_city") or specs.get("mpg_highway")
                if mpg and mpg >= criteria["min_mpg"]:
                    score += 2
                    match_reasons.append(f"MPG: {mpg}")
            
            # Check horsepower criteria
            if "min_horsepower" in criteria:
                hp = specs.get("horsepower", 0)
                if hp >= criteria["min_horsepower"]:
                    score += 2
                    match_reasons.append(f"HP: {hp}")
            
            # Check seats criteria
            if "min_seats" in criteria:
                seats = specs.get("seats", 5)
                if seats >= criteria["min_seats"]:
                    score += 1
                    match_reasons.append(f"Seats: {seats}")
            
            # Check category
            if "category" in criteria:
                car_category = specs.get("category", "").lower()
                if criteria["category"] in car_category:
                    score += 1
            
            # Check use_cases
            if "use_cases" in criteria:
                car_use_cases = specs.get("use_cases", [])
                for use_case in criteria["use_cases"]:
                    if use_case in car_use_cases:
                        score += 1
                        match_reasons.append(f"Use case: {use_case}")
            
            # If score > 0, it's a match
            if score > 0:
                matches.append({
                    "brand": brand,
                    "model": model,
                    "match_score": score / 10.0,  # Normalize to 0-1
                    "key_features": match_reasons,
                    "specs": {
                        "year": specs.get("year", 2023),
                        "mpg": specs.get("mpg") or specs.get("mpg_city"),
                        "horsepower": specs.get("horsepower", 0),
                        "price_range": specs.get("price_range", "N/A"),
                        "category": specs.get("category", "unknown")
                    }
                })
    
    # Sort by match score and return top matches
    matches.sort(key=lambda x: x["match_score"], reverse=True)
    return matches[:10]  # Top 10 matches

def create_enriched_recommendations():
    """
    Create enriched recommendations based on car_specs.json
    """
    # Load car specs
    print("Loading car specs...")
    with open(SPECS_PATH, 'r', encoding='utf-8') as f:
        specs_data = json.load(f)
    
    print(f"Loaded {len(specs_data)} brands")
    
    # Define recommendation categories with criteria
    categories = {
        "fuel_efficiency": {
            "title": "Voitures Économiques",
            "description": "Voitures avec excellente consommation de carburant",
            "criteria": {
                "min_mpg": 40,
                "use_cases": ["économique", "city"]
            },
            "recommended_specs": {
                "min_mpg": 40,
                "max_price": 35000
            }
        },
        "performance": {
            "title": "Voitures Performantes",
            "description": "Voitures sportives avec haute puissance",
            "criteria": {
                "min_horsepower": 300,
                "use_cases": ["sport", "performance"]
            },
            "recommended_specs": {
                "min_horsepower": 300,
                "category": "sport"
            }
        },
        "family": {
            "title": "Voitures Familiales",
            "description": "Voitures adaptées aux familles nombreuses",
            "criteria": {
                "min_seats": 7,
                "category": "suv"
            },
            "recommended_specs": {
                "min_seats": 7,
                "min_safety_rating": 4.5,
                "category": "suv"
            }
        },
        "budget": {
            "title": "Voitures Budget",
            "description": "Voitures abordables et économiques",
            "criteria": {
                "max_price": 20000,
                "use_cases": ["quotidien", "économique"]
            },
            "recommended_specs": {
                "max_price": 20000,
                "min_mpg": 30
            }
        },
        "luxury": {
            "title": "Voitures de Luxe",
            "description": "Voitures haut de gamme",
            "criteria": {
                "min_price": 50000,
                "use_cases": ["luxury"]
            },
            "recommended_specs": {
                "min_price": 50000,
                "min_horsepower": 250
            }
        },
        "electric_hybrid": {
            "title": "Électriques & Hybrides",
            "description": "Voitures électriques et hybrides",
            "criteria": {
                "fuel": "hybrid",
                "use_cases": ["eco"]
            },
            "recommended_specs": {
                "fuel": "hybrid",
                "min_mpg": 45
            }
        },
        "compact": {
            "title": "Voitures Compactes",
            "description": "Voitures compactes pour la ville",
            "criteria": {
                "category": "compact",
                "use_cases": ["city"]
            },
            "recommended_specs": {
                "category": "compact",
                "max_price": 30000
            }
        },
        "suv": {
            "title": "SUVs",
            "description": "SUVs pour tous usages",
            "criteria": {
                "category": "suv"
            },
            "recommended_specs": {
                "category": "suv",
                "min_seats": 5
            }
        }
    }
    
    # Generate recommendations for each category
    recommendations = {}
    
    for category_key, category_info in categories.items():
        print(f"\nAnalyzing category: {category_info['title']}...")
        matches = analyze_cars_for_category(specs_data, category_info["criteria"])
        
        if matches:
            recommendations[category_key] = {
                "title": category_info["title"],
                "description": category_info.get("description", ""),
                "criteria": category_info["criteria"],
                "recommended_specs": category_info.get("recommended_specs", {}),
                "vehicles": []
            }
            
            for match in matches:
                recommendations[category_key]["vehicles"].append({
                    "brand": match["brand"],
                    "model": match["model"],
                    "match_score": round(match["match_score"], 2),
                    "key_features": match["key_features"],
                    "year": match["specs"]["year"],
                    "mpg": match["specs"]["mpg"],
                    "horsepower": match["specs"]["horsepower"],
                    "price_range": match["specs"]["price_range"],
                    "category": match["specs"]["category"]
                })
            
            print(f"  Found {len(matches)} matches")
        else:
            print(f"  No matches found")
    
    # Save enriched recommendations
    print(f"\nSaving enriched recommendations to {RECOMMENDATIONS_PATH}")
    with open(RECOMMENDATIONS_PATH, 'w', encoding='utf-8') as f:
        json.dump(recommendations, f, indent=2, ensure_ascii=False)
    
    print(f"\nDone! Created {len(recommendations)} recommendation categories")
    for cat, data in recommendations.items():
        print(f"  - {data['title']}: {len(data['vehicles'])} vehicles")

if __name__ == "__main__":
    print("=" * 60)
    print("ENRICHING CAR RECOMMENDATIONS")
    print("=" * 60)
    print("\nThis script will:")
    print("1. Analyze car_specs.json")
    print("2. Create recommendations based on actual specs")
    print("3. Enrich car_recommendations.json")
    print("\nStarting...\n")
    
    create_enriched_recommendations()






