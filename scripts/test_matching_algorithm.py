"""
Script de test pour vérifier que l'algorithme de matching fonctionne
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.recommendation_engine import RecommendationEngine
from src.chatbot.criteria_extractor import CriteriaExtractor

def test_matching_algorithm():
    """Test l'algorithme de matching"""
    
    print("=" * 60)
    print("🧪 TEST DE L'ALGORITHME DE MATCHING")
    print("=" * 60)
    
    # Initialize engines
    engine = RecommendationEngine()
    extractor = CriteriaExtractor()
    
    # Test 1: Vérifier que les données sont chargées
    print("\n📊 Test 1: Vérification du chargement des données")
    print("-" * 60)
    
    if not engine.specs_db:
        print("❌ ERREUR: car_specs.json n'est pas chargé!")
        return
    else:
        num_brands = len(engine.specs_db)
        num_models = sum(len(models) for models in engine.specs_db.values())
        print(f"✅ car_specs.json chargé: {num_brands} marques, {num_models} modèles")
    
    # Test 2: Extraction de critères depuis texte
    print("\n📝 Test 2: Extraction de critères depuis texte")
    print("-" * 60)
    
    test_texts = [
        "Je cherche une voiture de famille avec prix moins de 30000€",
        "Voitures économes en carburant, au moins 35 MPG",
        "SUV avec budget 50000€"
    ]
    
    for text in test_texts:
        criteria = extractor.extract_criteria(text)
        print(f"\nTexte: '{text}'")
        print(f"Critères extraits: {criteria}")
    
    # Test 3: Matching avec critères simples
    print("\n🎯 Test 3: Matching avec critères simples")
    print("-" * 60)
    
    test_criteria = [
        {"max_price": 30000, "use_cases": ["family"]},
        {"min_mpg": 35, "category": "sedan"},
        {"max_price": 50000, "category": "suv", "min_horsepower": 200}
    ]
    
    for i, criteria in enumerate(test_criteria, 1):
        print(f"\n🔍 Critères {i}: {criteria}")
        matches = engine.match_cars_by_criteria(criteria, limit=5)
        
        if matches:
            print(f"✅ {len(matches)} voiture(s) trouvée(s):")
            for j, match in enumerate(matches, 1):
                print(f"   {j}. {match['brand']} {match['model']} (Score: {match['score']:.2%})")
        else:
            print("❌ Aucune voiture trouvée")
    
    # Test 4: Vérifier le scoring
    print("\n📊 Test 4: Vérification du scoring")
    print("-" * 60)
    
    criteria = {"max_price": 30000, "min_mpg": 30}
    matches = engine.match_cars_by_criteria(criteria, limit=3)
    
    if matches:
        print("Top 3 voitures avec scores détaillés:")
        for match in matches:
            print(f"\n🏆 {match['brand']} {match['model']}")
            print(f"   Score total: {match['score']:.2%}")
            if match.get('match_details'):
                print("   Détails:")
                for key, value in match['match_details'].items():
                    print(f"     - {key}: {value}")
    
    # Test 5: Vérifier le filtre strict use_cases
    print("\n🔍 Test 5: Vérification du filtre strict use_cases")
    print("-" * 60)
    
    criteria = {"use_cases": ["family"]}
    matches = engine.match_cars_by_criteria(criteria, limit=5)
    
    if matches:
        print(f"✅ {len(matches)} voiture(s) avec use_case 'family':")
        for match in matches:
            use_cases = match.get('use_cases', [])
            print(f"   - {match['brand']} {match['model']}: {use_cases}")
    
    print("\n" + "=" * 60)
    print("✅ TESTS TERMINÉS")
    print("=" * 60)

if __name__ == "__main__":
    test_matching_algorithm()



