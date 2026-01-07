"""
Test rapide pour vérifier que les tests fonctionnent
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

print("="*60)
print("🧪 TEST RAPIDE DES COMPOSANTS ML")
print("="*60)

# Test YOLO
print("\n1. Test YOLO Engine...")
try:
    from src.yolo_engine import YOLOEngine
    import numpy as np
    
    yolo = YOLOEngine()
    dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    detections = yolo.detect_cars(dummy_image)
    
    print(f"   ✅ YOLO initialisé: {len(detections)} détections")
except Exception as e:
    print(f"   ❌ Erreur YOLO: {e}")

# Test CNN
print("\n2. Test CNN Classifier...")
try:
    from src.cnn_classifier import CNNClassifier
    from src.config import CNN_MODEL_PATH
    import numpy as np
    
    cnn = CNNClassifier(CNN_MODEL_PATH)
    if cnn.model is not None:
        dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        result = cnn.classify(dummy_image)
        print(f"   ✅ CNN initialisé: {result.get('brand', 'N/A')} ({result.get('confidence', 0):.2%})")
    else:
        print("   ⚠️  CNN model non disponible (normal si pas encore entraîné)")
except Exception as e:
    print(f"   ❌ Erreur CNN: {e}")

# Test Pipeline
print("\n3. Test Pipeline Orchestrator...")
try:
    from src.ml_pipeline.pipeline_orchestrator import MLPipelineOrchestrator
    import numpy as np
    
    pipeline = MLPipelineOrchestrator(cache_enabled=False)
    dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    result = pipeline.process_from_array(dummy_image)
    
    print(f"   ✅ Pipeline fonctionne: {result.get('success', False)}")
    print(f"   ✅ Détections: {len(result.get('detections', []))}")
except Exception as e:
    print(f"   ❌ Erreur Pipeline: {e}")

print("\n" + "="*60)
print("✅ Tests rapides terminés!")
print("="*60)



