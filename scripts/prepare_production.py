"""
Script pour préparer l'environnement de production
Vérifie que tout est prêt pour le déploiement
"""
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import MODELS_DIR, DATA_DIR, LOGS_DIR
from src.config_production import get_best_cnn_model, PRODUCTION_CONFIG

def check_production_readiness():
    """Vérifie que l'environnement est prêt pour la production"""
    print("="*60)
    print("🚀 VÉRIFICATION PRÉPARATION PRODUCTION")
    print("="*60)
    print()
    
    issues = []
    warnings = []
    
    # 1. Vérifier les modèles
    print("📦 Vérification des modèles...")
    yolo_path = MODELS_DIR / "yolo_model.pt"
    cnn_path, cnn_name = get_best_cnn_model()
    
    if not yolo_path.exists():
        issues.append("❌ YOLO model not found")
    else:
        size_mb = yolo_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ YOLO model: {size_mb:.1f} MB")
    
    if not cnn_path:
        issues.append("❌ CNN model not found")
    else:
        size_mb = cnn_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ CNN model ({cnn_name}): {size_mb:.1f} MB")
    
    # 2. Vérifier les dossiers
    print("\n📁 Vérification des dossiers...")
    required_dirs = [MODELS_DIR, DATA_DIR, LOGS_DIR]
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"   ✅ {dir_path.name}/")
        else:
            issues.append(f"❌ Directory missing: {dir_path}")
    
    # 3. Vérifier les fichiers de données
    print("\n📊 Vérification des fichiers de données...")
    from src.config import CAR_SPECS_DB, RECOMMENDATIONS_DB
    
    if CAR_SPECS_DB.exists():
        print(f"   ✅ car_specs.json")
    else:
        warnings.append("⚠️  car_specs.json not found")
    
    if RECOMMENDATIONS_DB.exists():
        print(f"   ✅ car_recommendations.json")
    else:
        warnings.append("⚠️  car_recommendations.json not found")
    
    # 4. Vérifier les variables d'environnement
    print("\n🔐 Vérification de la configuration...")
    required_env = ["POSTGRES_HOST", "POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB"]
    missing_env = []
    
    for env_var in required_env:
        if not os.getenv(env_var):
            missing_env.append(env_var)
    
    if missing_env:
        warnings.append(f"⚠️  Variables d'environnement manquantes: {', '.join(missing_env)}")
        print(f"   ⚠️  Certaines variables d'environnement ne sont pas définies")
    else:
        print("   ✅ Variables d'environnement configurées")
    
    # 5. Vérifier les dépendances
    print("\n📚 Vérification des dépendances...")
    required_packages = [
        "tensorflow", "ultralytics", "streamlit", 
        "psycopg2", "numpy", "opencv-python"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"   ✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"   ❌ {package}")
    
    if missing_packages:
        issues.append(f"❌ Packages manquants: {', '.join(missing_packages)}")
    
    # Résumé
    print("\n" + "="*60)
    print("📊 RÉSUMÉ")
    print("="*60)
    
    if issues:
        print("\n❌ PROBLÈMES CRITIQUES:")
        for issue in issues:
            print(f"   {issue}")
        print("\n⚠️  Le déploiement ne peut pas continuer avec ces problèmes.")
        return False
    
    if warnings:
        print("\n⚠️  AVERTISSEMENTS:")
        for warning in warnings:
            print(f"   {warning}")
        print("\n💡 Ces avertissements n'empêchent pas le déploiement mais doivent être vérifiés.")
    
    if not issues and not warnings:
        print("\n✅ Tout est prêt pour la production !")
    elif not issues:
        print("\n✅ Prêt pour la production (avec avertissements)")
    
    return len(issues) == 0

if __name__ == "__main__":
    success = check_production_readiness()
    sys.exit(0 if success else 1)



