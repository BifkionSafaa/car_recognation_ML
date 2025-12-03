"""
Script de monitoring pour la production
Surveille les performances et envoie des alertes si nécessaire
"""
import sys
import time
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
from src.config_production import PRODUCTION_CONFIG

def monitor_production():
    """Monitor les performances en production"""
    print("="*60)
    print("📊 MONITORING PRODUCTION")
    print("="*60)
    print()
    
    # Initialiser le pipeline
    try:
        pipeline = MLPipelineOrchestrator(
            cache_enabled=PRODUCTION_CONFIG["enable_cache"],
            cache_max_size=PRODUCTION_CONFIG["cache_max_size"],
            monitoring_enabled=PRODUCTION_CONFIG["enable_monitoring"]
        )
        print("✅ Pipeline initialisé")
    except Exception as e:
        print(f"❌ Erreur d'initialisation: {e}")
        return False
    
    # Récupérer les statistiques
    stats = pipeline.get_performance_stats()
    
    print("\n📈 STATISTIQUES DE PERFORMANCE")
    print("-" * 60)
    
    if "monitoring" in stats and stats["monitoring"]:
        monitoring = stats["monitoring"]
        
        # Latence
        if "avg_latency" in monitoring:
            avg_latency = monitoring["avg_latency"]
            print(f"⏱️  Latence moyenne: {avg_latency:.3f}s")
            
            if avg_latency > PRODUCTION_CONFIG["high_latency_threshold"]:
                print(f"   ⚠️  ALERTE: Latence élevée (> {PRODUCTION_CONFIG['high_latency_threshold']}s)")
        
        # Throughput
        if "throughput" in monitoring:
            throughput = monitoring["throughput"]
            print(f"🚀 Débit: {throughput:.2f} images/sec")
        
        # Requêtes
        if "total_requests" in monitoring:
            total = monitoring["total_requests"]
            errors = monitoring.get("error_count", 0)
            print(f"📊 Requêtes totales: {total}")
            print(f"   ✅ Succès: {total - errors}")
            print(f"   ❌ Erreurs: {errors}")
            
            if errors > 0:
                error_rate = (errors / total) * 100
                print(f"   ⚠️  Taux d'erreur: {error_rate:.2f}%")
                if error_rate > 5:
                    print(f"   🚨 ALERTE: Taux d'erreur élevé (> 5%)")
    
    # Cache stats
    if hasattr(pipeline, 'cache') and pipeline.cache:
        cache_stats = pipeline.cache.get_stats()
        if cache_stats:
            print(f"\n💾 CACHE")
            print(f"   Hits: {cache_stats.get('hits', 0)}")
            print(f"   Misses: {cache_stats.get('misses', 0)}")
            hit_rate = cache_stats.get('hit_rate', 0)
            print(f"   Taux de hit: {hit_rate:.1f}%")
    
    # Device info
    device_info = pipeline.get_device_info()
    if device_info:
        print(f"\n🖥️  HARDWARE")
        print(f"   Device: {device_info.get('device', 'unknown')}")
        if "gpu_available" in device_info:
            print(f"   GPU: {'✅' if device_info['gpu_available'] else '❌'}")
    
    print("\n" + "="*60)
    print(f"⏰ Dernière vérification: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    return True

if __name__ == "__main__":
    monitor_production()



