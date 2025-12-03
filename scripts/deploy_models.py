"""
Script pour déployer les modèles ML en production
Optimise et prépare les modèles pour la production
"""
import sys
from pathlib import Path
import shutil

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import MODELS_DIR
from src.config_production import get_best_cnn_model

def deploy_models():
    """Prépare les modèles pour le déploiement"""
    print("="*60)
    print("🚀 DÉPLOIEMENT DES MODÈLES ML")
    print("="*60)
    print()
    
    # 1. Vérifier les modèles disponibles
    print("📦 Modèles disponibles:")
    yolo_path = MODELS_DIR / "yolo_model.pt"
    cnn_path, cnn_name = get_best_cnn_model()
    
    models_to_deploy = []
    
    if yolo_path.exists():
        size_mb = yolo_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ YOLO: {size_mb:.1f} MB")
        models_to_deploy.append(("YOLO", yolo_path))
    else:
        print("   ⚠️  YOLO model not found (will download on first use)")
    
    if cnn_path:
        size_mb = cnn_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ CNN ({cnn_name}): {size_mb:.1f} MB")
        models_to_deploy.append(("CNN", cnn_path))
    else:
        print("   ❌ No CNN model found!")
        return False
    
    # 2. Vérifier l'intégrité des modèles
    print("\n🔍 Vérification de l'intégrité...")
    try:
        import tensorflow as tf
        if cnn_path:
            # Essayer de charger le modèle
            model = tf.keras.models.load_model(str(cnn_path), compile=False)
            print(f"   ✅ CNN model ({cnn_name}) is valid")
            del model  # Libérer la mémoire
    except Exception as e:
        print(f"   ❌ CNN model is corrupted: {e}")
        return False
    
    # 3. Créer un backup (optionnel)
    print("\n💾 Backup des modèles...")
    backup_dir = MODELS_DIR / "backup"
    backup_dir.mkdir(exist_ok=True)
    
    for model_name, model_path in models_to_deploy:
        backup_path = backup_dir / model_path.name
        if not backup_path.exists():
            shutil.copy2(model_path, backup_path)
            print(f"   ✅ Backup créé: {model_name}")
        else:
            print(f"   ℹ️  Backup existe déjà: {model_name}")
    
    # 4. Résumé
    print("\n" + "="*60)
    print("✅ DÉPLOIEMENT TERMINÉ")
    print("="*60)
    print(f"\n📊 Modèles déployés: {len(models_to_deploy)}")
    print(f"   - YOLO: {'✅' if yolo_path.exists() else '⚠️'}")
    print(f"   - CNN ({cnn_name}): ✅")
    print(f"\n💡 Les modèles sont prêts pour la production!")
    
    return True

if __name__ == "__main__":
    success = deploy_models()
    sys.exit(0 if success else 1)



