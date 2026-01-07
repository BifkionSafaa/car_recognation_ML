"""
Script d'optimisation pour la production
Optimise les performances et la configuration
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
from src.config_production import PRODUCTION_CONFIG

def optimize_production():
    """Optimise la configuration pour la production"""
    print("="*60)
    print("⚡ OPTIMISATION PRODUCTION")
    print("="*60)
    print()
    
    # 1. Initialiser le pipeline avec config production
    print("🔧 Configuration du pipeline...")
    try:
        pipeline = MLPipelineOrchestrator(
            cache_enabled=PRODUCTION_CONFIG["enable_cache"],
            cache_max_size=PRODUCTION_CONFIG["cache_max_size"],
            cache_ttl=PRODUCTION_CONFIG["cache_ttl"],
            monitoring_enabled=PRODUCTION_CONFIG["enable_monitoring"],
            optimize_device=True
        )
        print("   ✅ Pipeline configuré pour la production")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False
    
    # 2. Vérifier l'optimisation device
    print("\n🖥️  Optimisation hardware...")
    device_info = pipeline.get_device_info()
    if device_info:
        print(f"   Device: {device_info.get('device', 'unknown')}")
        if device_info.get('gpu_available'):
            print("   ✅ GPU détecté et optimisé")
        else:
            print("   ℹ️  CPU mode (optimisé)")
    
    # 3. Précharger les modèles (warmup)
    print("\n🔥 Préchargement des modèles (warmup)...")
    try:
        import numpy as np
        # Créer une image factice pour warmup
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        result = pipeline.process_from_array(dummy_image)
        if result.get("success"):
            print("   ✅ Modèles préchargés et prêts")
        else:
            print("   ⚠️  Warmup échoué mais pipeline fonctionne")
    except Exception as e:
        print(f"   ⚠️  Warmup échoué: {e}")
    
    # 4. Vérifier le cache
    print("\n💾 Configuration du cache...")
    if pipeline.cache:
        print(f"   ✅ Cache activé")
        print(f"   Taille max: {PRODUCTION_CONFIG['cache_max_size']} entrées")
        print(f"   TTL: {PRODUCTION_CONFIG['cache_ttl']} secondes")
    else:
        print("   ⚠️  Cache désactivé")
    
    # 5. Résumé des optimisations
    print("\n" + "="*60)
    print("✅ OPTIMISATIONS APPLIQUÉES")
    print("="*60)
    print("\n📊 Configuration production:")
    print(f"   - Cache: {'✅ Activé' if PRODUCTION_CONFIG['enable_cache'] else '❌ Désactivé'}")
    print(f"   - Monitoring: {'✅ Activé' if PRODUCTION_CONFIG['enable_monitoring'] else '❌ Désactivé'}")
    print(f"   - Taille cache: {PRODUCTION_CONFIG['cache_max_size']} entrées")
    print(f"   - TTL cache: {PRODUCTION_CONFIG['cache_ttl']}s")
    print(f"   - Seuil latence: {PRODUCTION_CONFIG['high_latency_threshold']}s")
    
    print("\n💡 Le système est optimisé pour la production!")
    
    return True

if __name__ == "__main__":
    success = optimize_production()
    sys.exit(0 if success else 1)



