"""
Script simplifié pour analyser l'équilibrage du dataset
"""
import sys
from pathlib import Path
import scipy.io
import numpy as np
from collections import Counter

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import CARS_TRAIN_ANNOS_PATH, TRAIN_DIR, CARS_META_PATH

print("="*60)
print("🔍 ANALYSE D'ÉQUILIBRAGE DU DATASET STANFORD CARS")
print("="*60)

# Charger les annotations train
print("\n📂 Chargement des annotations train...")
if not CARS_TRAIN_ANNOS_PATH.exists():
    print(f"❌ Fichier non trouvé: {CARS_TRAIN_ANNOS_PATH}")
    sys.exit(1)

mat = scipy.io.loadmat(CARS_TRAIN_ANNOS_PATH)
annotations = mat['annotations'][0]

# Extraire les class IDs
class_ids = []
for ann in annotations:
    if 'class' in ann.dtype.names:
        class_id = ann['class'][0, 0] - 1  # -1 car classes commencent à 1
        class_ids.append(class_id)

# Compter les occurrences
class_counts = Counter(class_ids)
total_images = len(class_ids)
num_classes = len(class_counts)

print(f"✅ {total_images} images chargées")
print(f"✅ {num_classes} classes uniques")

# Statistiques
counts = list(class_counts.values())
min_count = min(counts)
max_count = max(counts)
mean_count = np.mean(counts)
std_count = np.std(counts)
ratio = max_count / min_count if min_count > 0 else float('inf')

print(f"\n📊 STATISTIQUES DE DISTRIBUTION:")
print(f"   - Minimum: {min_count} images/classe")
print(f"   - Maximum: {max_count} images/classe")
print(f"   - Moyenne: {mean_count:.1f} images/classe")
print(f"   - Écart-type: {std_count:.1f}")
print(f"   - Ratio max/min: {ratio:.2f}x")

# Évaluation de l'équilibrage
print(f"\n📈 ÉVALUATION DE L'ÉQUILIBRAGE:")
if ratio > 3.0:
    print(f"   ⚠️ DÉSÉQUILIBRÉ: Ratio {ratio:.1f}x")
    print(f"   → Certaines classes ont {ratio:.1f}x plus d'images que d'autres")
    print(f"   → Cela peut causer des problèmes d'entraînement")
elif ratio > 2.0:
    print(f"   ⚠️ LÉGÈREMENT DÉSÉQUILIBRÉ: Ratio {ratio:.1f}x")
    print(f"   → Acceptable mais à surveiller")
else:
    print(f"   ✅ RELATIVEMENT ÉQUILIBRÉ: Ratio {ratio:.1f}x")
    print(f"   → Distribution acceptable")

# Charger les noms de classes
if CARS_META_PATH.exists():
    meta = scipy.io.loadmat(CARS_META_PATH)
    class_names = [name[0] for name in meta['class_names'][0]]
else:
    class_names = [f"Class {i}" for i in range(196)]

# Top 10 classes les plus/moins représentées
sorted_classes = sorted(class_counts.items(), key=lambda x: x[1])

print(f"\n🔻 TOP 10 CLASSES AVEC LE MOINS D'IMAGES:")
for i, (class_id, count) in enumerate(sorted_classes[:10], 1):
    class_name = class_names[class_id] if class_id < len(class_names) else f"Class {class_id}"
    print(f"   {i:2d}. {class_name:50s} → {count:3d} images")

print(f"\n🔺 TOP 10 CLASSES AVEC LE PLUS D'IMAGES:")
for i, (class_id, count) in enumerate(sorted_classes[-10:][::-1], 1):
    class_name = class_names[class_id] if class_id < len(class_names) else f"Class {class_id}"
    print(f"   {i:2d}. {class_name:50s} → {count:3d} images")

# Classes déséquilibrées
threshold_low = mean_count - std_count
threshold_high = mean_count + std_count

unbalanced_low = [cls for cls, count in class_counts.items() if count < threshold_low]
unbalanced_high = [cls for cls, count in class_counts.items() if count > threshold_high]

print(f"\n⚠️ CLASSES DÉSÉQUILIBRÉES:")
print(f"   - Classes avec peu d'images (< {threshold_low:.1f}): {len(unbalanced_low)}")
print(f"   - Classes avec beaucoup d'images (> {threshold_high:.1f}): {len(unbalanced_high)}")

print("\n" + "="*60)
print("✅ ANALYSE TERMINÉE")
print("="*60)










