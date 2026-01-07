"""
Script de Fine-tuning pour EfficientNet-B7
Reprend l'entraînement depuis le meilleur modèle (epoch 120) avec paramètres optimisés
Objectif: Améliorer de 64.46% à 70%+ de précision
"""
import sys
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# TensorFlow/Keras
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from tensorflow.keras.optimizers import Adam

# Configuration du projet
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import (
    CNN_NUM_CLASSES, TRAIN_DIR, TEST_DIR, MODELS_DIR
)

# Configuration EfficientNet-B7
EFFICIENTNET_INPUT_SIZE = (256, 256)
EFFICIENTNET_BATCH_SIZE = 8  # Ajustez selon votre RAM
EFFICIENTNET_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"

print("=" * 60)
print("🔧 FINE-TUNING EFFICIENTNET-B7")
print("=" * 60)
print(f"📁 Modèle à charger: {EFFICIENTNET_MODEL_PATH}")
print(f"🎯 Objectif: Améliorer de 64.46% à 70%+")
print("=" * 60)

# Vérifier que le modèle existe
if not EFFICIENTNET_MODEL_PATH.exists():
    print(f"❌ Erreur: Modèle introuvable à {EFFICIENTNET_MODEL_PATH}")
    print("💡 Entraînez d'abord EfficientNet-B7 avec le notebook 10_train_efficientnet.ipynb")
    sys.exit(1)

# ============================================
# 1. CHARGER LE MODÈLE (depuis epoch 120)
# ============================================
print("\n📦 Chargement du modèle...")
model = load_model(str(EFFICIENTNET_MODEL_PATH))
print("✅ Modèle chargé avec succès")

# Afficher les informations du modèle
current_lr = float(tf.keras.backend.get_value(model.optimizer.learning_rate))
print(f"📊 Learning rate actuel: {current_lr:.2e}")

# ============================================
# 2. CONFIGURATION DU FINE-TUNING
# ============================================
print("\n⚙️ Configuration du fine-tuning...")

# Paramètres optimisés pour améliorer la précision
RESUME_INITIAL_EPOCH = 120  # Reprendre depuis le meilleur modèle
TARGET_EPOCHS = 500  # Plus d'epochs pour permettre plus d'apprentissage
NEW_LEARNING_RATE = 3e-7  # Augmenté de 1.875e-07 à 3e-07 pour apprendre plus vite

# Dégeler plus de couches pour un fine-tuning plus profond
# EfficientNet-B7 a environ 813 couches
LAYERS_TO_UNFREEZE = 200  # Dégeler les 200 dernières couches (au lieu de moins)

print(f"   - Epoch initial: {RESUME_INITIAL_EPOCH}")
print(f"   - Epochs cibles: {TARGET_EPOCHS}")
print(f"   - Nouveau learning rate: {NEW_LEARNING_RATE:.2e}")
print(f"   - Couches à dégeler: {LAYERS_TO_UNFREEZE}")

# Dégeler plus de couches pour fine-tuning plus profond
try:
    # D'abord, geler toutes les couches
    for layer in model.layers:
        layer.trainable = False
    
    # Trouver et dégeler les couches du modèle de base EfficientNet
    # EfficientNet est généralement la première couche ou dans les premières couches
    base_model_found = False
    
    # Méthode 1: Chercher une couche avec beaucoup de sous-couches (EfficientNet a ~813 couches)
    for layer in model.layers:
        if hasattr(layer, 'layers') and len(layer.layers) > 100:
            # Probablement EfficientNet
            base_model = layer
            base_model_found = True
            print(f"✅ Modèle de base trouvé: {layer.name} ({len(layer.layers)} couches)")
            break
    
    # Méthode 2: Chercher par nom
    if not base_model_found:
        for layer in model.layers:
            if 'efficientnet' in layer.name.lower():
                base_model = layer
                base_model_found = True
                print(f"✅ Modèle de base trouvé par nom: {layer.name}")
                break
    
    if base_model_found and hasattr(base_model, 'layers'):
        # Dégeler les dernières couches d'EfficientNet
        total_layers = len(base_model.layers)
        frozen_count = 0
        trainable_count = 0
        
        for i, layer in enumerate(base_model.layers):
            if i >= total_layers - LAYERS_TO_UNFREEZE:
                layer.trainable = True
                trainable_count += 1
            else:
                layer.trainable = False
                frozen_count += 1
        
        print(f"   - Couches EfficientNet gelées: {frozen_count}")
        print(f"   - Couches EfficientNet dégelées: {trainable_count}")
        
        # Dégeler aussi les couches de classification (Dense, Dropout, etc.)
        for layer in model.layers:
            if 'dense' in layer.name.lower() or 'dropout' in layer.name.lower():
                layer.trainable = True
                trainable_count += 1
    else:
        # Si on ne trouve pas, dégeler les dernières couches du modèle complet
        print("⚠️ Impossible de trouver le modèle de base EfficientNet")
        print("   Dégel des dernières couches du modèle complet...")
        total_layers = len(model.layers)
        trainable_count = 0
        
        for i, layer in enumerate(model.layers):
            if i >= total_layers - LAYERS_TO_UNFREEZE or 'dense' in layer.name.lower():
                layer.trainable = True
                trainable_count += 1
            else:
                layer.trainable = False
        
        print(f"   - Couches dégelées: {trainable_count}")
    
    # Compiler avec le nouveau learning rate
    model.compile(
        optimizer=Adam(learning_rate=NEW_LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy', 'top_k_categorical_accuracy']
    )
    print(f"✅ Modèle recompilé avec learning rate: {NEW_LEARNING_RATE:.2e}")
    
except Exception as e:
    print(f"⚠️ Erreur lors du dégel des couches: {e}")
    import traceback
    traceback.print_exc()
    print("   Continuons avec le modèle tel quel...")
    # Recompiler quand même avec le nouveau LR
    model.compile(
        optimizer=Adam(learning_rate=NEW_LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy', 'top_k_categorical_accuracy']
    )

# ============================================
# 3. PRÉPARATION DES DONNÉES
# ============================================
print("\n📂 Préparation des données...")

# Data augmentation améliorée
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],
    fill_mode='nearest'
)

val_datagen = ImageDataGenerator(rescale=1./255)

# Générateurs
train_generator = train_datagen.flow_from_directory(
    str(TRAIN_DIR),
    target_size=EFFICIENTNET_INPUT_SIZE,
    batch_size=EFFICIENTNET_BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

val_generator = val_datagen.flow_from_directory(
    str(TEST_DIR),
    target_size=EFFICIENTNET_INPUT_SIZE,
    batch_size=EFFICIENTNET_BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

print(f"✅ {train_generator.samples} images d'entraînement")
print(f"✅ {val_generator.samples} images de validation")

# ============================================
# 4. CALLBACKS OPTIMISÉS
# ============================================
print("\n🔔 Configuration des callbacks...")

# Early stopping avec plus de patience
early_stopping = EarlyStopping(
    monitor='val_accuracy',
    patience=50,  # Augmenté de 30 à 50 pour permettre plus d'apprentissage
    restore_best_weights=True,
    verbose=1
)

# Reduce LR avec patience ajustée
reduce_lr = ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.5,
    patience=20,  # Augmenté de 15 à 20
    min_lr=1e-8,
    verbose=1
)

# Model checkpoint
checkpoint = ModelCheckpoint(
    filepath=str(EFFICIENTNET_MODEL_PATH),
    monitor='val_accuracy',
    save_best_only=True,
    save_weights_only=False,
    verbose=1
)

callbacks = [early_stopping, reduce_lr, checkpoint]

print("   - Early Stopping: patience=50 (augmenté)")
print("   - Reduce LR on Plateau: patience=20")
print("   - Model Checkpoint: activé")

# ============================================
# 5. ENTRAÎNEMENT
# ============================================
print("\n" + "=" * 60)
print("🚀 DÉMARRAGE DU FINE-TUNING")
print("=" * 60)
print(f"   📊 Epochs: {TARGET_EPOCHS}")
print(f"   📦 Batch size: {EFFICIENTNET_BATCH_SIZE}")
print(f"   🖼️  Input size: {EFFICIENTNET_INPUT_SIZE}")
print(f"   🏷️  Classes: {CNN_NUM_CLASSES}")
print(f"   🔢 Epoch initial: {RESUME_INITIAL_EPOCH}")
print(f"   📈 Learning rate: {NEW_LEARNING_RATE:.2e}")
print("\n⏳ Cela peut prendre plusieurs heures...")
print("=" * 60 + "\n")

# Calculer steps_per_epoch et validation_steps
steps_per_epoch = len(train_generator)
validation_steps = len(val_generator)

print(f"📊 Steps per epoch: {steps_per_epoch}")
print(f"📊 Validation steps: {validation_steps}\n")

# Démarrer l'entraînement
try:
    history = model.fit(
        train_generator,
        epochs=TARGET_EPOCHS,
        steps_per_epoch=steps_per_epoch,
        validation_data=val_generator,
        validation_steps=validation_steps,
        callbacks=callbacks,
        verbose=1,
        initial_epoch=RESUME_INITIAL_EPOCH
    )
    
    print("\n" + "=" * 60)
    print("✅ FINE-TUNING TERMINÉ!")
    print("=" * 60)
    
    # Afficher les résultats
    if 'val_accuracy' in history.history:
        best_val_acc = max(history.history['val_accuracy'])
        best_epoch = history.history['val_accuracy'].index(best_val_acc) + RESUME_INITIAL_EPOCH
        print(f"\n📊 Résultats:")
        print(f"   - Meilleur modèle sauvegardé: {EFFICIENTNET_MODEL_PATH}")
        print(f"   - Epochs effectués: {len(history.history['loss'])}")
        print(f"   - Meilleure val_accuracy: {best_val_acc:.4f} ({best_val_acc*100:.2f}%)")
        print(f"   - Epoch du meilleur modèle: {best_epoch}")
        
        if best_val_acc > 0.70:
            print("\n🎉 Objectif atteint! Précision > 70%!")
        elif best_val_acc > 0.6446:
            improvement = (best_val_acc - 0.6446) * 100
            print(f"\n✅ Amélioration de {improvement:.2f}% par rapport à l'entraînement précédent!")
        else:
            print("\n⚠️ La précision n'a pas amélioré. Essayez d'ajuster les hyperparamètres.")
    
except KeyboardInterrupt:
    print("\n\n⚠️ Entraînement interrompu par l'utilisateur")
    print(f"💾 Le meilleur modèle a été sauvegardé à: {EFFICIENTNET_MODEL_PATH}")
except Exception as e:
    print(f"\n❌ Erreur lors de l'entraînement: {e}")
    import traceback
    traceback.print_exc()

