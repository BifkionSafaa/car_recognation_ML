"""
Script pour corriger les problèmes d'entraînement EfficientNetV2
Corrige le learning rate et dégèle les couches pour améliorer l'accuracy
"""
import sys
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# TensorFlow/Keras
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import load_model
from tensorflow.keras.optimizers import Adam

# Configuration du projet
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import MODELS_DIR

EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

print("="*60)
print("🔧 CORRECTION DU MODÈLE EFFICIENTNETV2")
print("="*60)

# Vérifier que le modèle existe
if not EFFICIENTNETV2_MODEL_PATH.exists():
    print(f"❌ Modèle introuvable: {EFFICIENTNETV2_MODEL_PATH}")
    print("💡 Entraînez d'abord le modèle avec le notebook 11_train_efficientnetv2.ipynb")
    sys.exit(1)

# Charger le modèle
print(f"\n📦 Chargement du modèle: {EFFICIENTNETV2_MODEL_PATH}")
model = load_model(str(EFFICIENTNETV2_MODEL_PATH))
print("✅ Modèle chargé")

# Trouver le modèle de base EfficientNetV2
base_model = None
for layer in model.layers:
    if 'efficientnetv2' in layer.name.lower() or hasattr(layer, 'layers'):
        base_model = layer
        break

if base_model is None:
    print("⚠️ Impossible de trouver le modèle de base EfficientNetV2")
    print("   Tentative de dégel des dernières couches du modèle complet...")
    total_layers = len(model.layers)
    layers_to_unfreeze = 100
    
    for i, layer in enumerate(model.layers):
        if i >= total_layers - layers_to_unfreeze:
            layer.trainable = True
        else:
            layer.trainable = False
    
    print(f"✅ {layers_to_unfreeze} dernières couches dégelées")
else:
    print(f"✅ Modèle de base trouvé: {base_model.name}")
    
    # Dégeler les dernières couches pour fine-tuning
    total_layers = len(base_model.layers)
    layers_to_unfreeze = 100  # Dégeler les 100 dernières couches
    
    frozen_count = 0
    trainable_count = 0
    
    for i, layer in enumerate(base_model.layers):
        if i >= total_layers - layers_to_unfreeze:
            layer.trainable = True
            trainable_count += 1
        else:
            layer.trainable = False
            frozen_count += 1
    
    print(f"   - Couches gelées: {frozen_count}")
    print(f"   - Couches dégelées: {trainable_count}")
    
    # Dégeler aussi les couches de classification
    for layer in model.layers:
        if 'dense' in layer.name.lower() or 'dropout' in layer.name.lower():
            layer.trainable = True
            trainable_count += 1
    
    print(f"   - Total couches entraînables: {trainable_count}")

# Recompiler avec un learning rate plus bas
NEW_LEARNING_RATE = 1e-5  # Réduit de 1e-4 à 1e-5

model.compile(
    optimizer=Adam(learning_rate=NEW_LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', 'top_k_categorical_accuracy']
)

print(f"\n✅ Modèle recompilé avec:")
print(f"   - Learning rate: {NEW_LEARNING_RATE:.2e} (réduit de 1e-4)")
print(f"   - Fine-tuning activé (couches dégelées)")

# Sauvegarder le modèle corrigé
print(f"\n💾 Sauvegarde du modèle corrigé...")
model.save(str(EFFICIENTNETV2_MODEL_PATH))
print(f"✅ Modèle sauvegardé: {EFFICIENTNETV2_MODEL_PATH}")

print("\n" + "="*60)
print("✅ CORRECTIONS APPLIQUÉES!")
print("="*60)
print("\n📋 CHANGEMENTS EFFECTUÉS:")
print("   1. ✅ Learning rate réduit: 1e-4 → 1e-5")
print("   2. ✅ Couches dégelées pour fine-tuning")
print("   3. ✅ Modèle recompilé et sauvegardé")
print("\n💡 Relancez l'entraînement dans votre notebook!")
print("   L'accuracy devrait s'améliorer progressivement.")

