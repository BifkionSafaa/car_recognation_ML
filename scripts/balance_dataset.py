"""
Script pour équilibrer le dataset Stanford Cars
Plusieurs méthodes disponibles : undersampling, oversampling, data augmentation
"""
import sys
from pathlib import Path
import scipy.io
import numpy as np
from collections import Counter
import random
import shutil
from sklearn.model_selection import train_test_split

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import CARS_TRAIN_ANNOS_PATH, CARS_META_PATH, TRAIN_DIR

print("="*100)
print("ÉQUILIBRAGE DU DATASET STANFORD CARS")
print("="*100)

# Charger les métadonnées
meta = scipy.io.loadmat(CARS_META_PATH)
class_names = [name[0] for name in meta['class_names'][0]]
ideal_pct = 100.0 / len(class_names)

# Charger les annotations
print("\n📂 Chargement des annotations...")
mat_train = scipy.io.loadmat(CARS_TRAIN_ANNOS_PATH)
annotations_train = mat_train['annotations'][0]

# Organiser les données par classe
data_by_class = {}
for ann in annotations_train:
    if 'class' in ann.dtype.names:
        class_id = ann['class'][0, 0] - 1
        filename = ann['fname'][0]
        image_path = TRAIN_DIR / filename
        
        if image_path.exists():
            if class_id not in data_by_class:
                data_by_class[class_id] = []
            data_by_class[class_id].append({
                'filename': filename,
                'class_id': class_id,
                'image_path': image_path
            })

total_images = sum(len(images) for images in data_by_class.values())
print(f"✅ {total_images} images chargées")
print(f"✅ {len(data_by_class)} classes trouvées")

# Analyser la distribution actuelle
class_counts = {class_id: len(images) for class_id, images in data_by_class.items()}
counts = list(class_counts.values())
min_count = min(counts)
max_count = max(counts)
mean_count = np.mean(counts)
median_count = np.median(counts)

print(f"\n📊 Distribution actuelle:")
print(f"   Minimum: {min_count} images/classe")
print(f"   Maximum: {max_count} images/classe")
print(f"   Moyenne: {mean_count:.1f} images/classe")
print(f"   Médiane: {median_count:.1f} images/classe")
print(f"   Ratio max/min: {max_count/min_count:.2f}x")

# ============================================
# MÉTHODES D'ÉQUILIBRAGE
# ============================================

print("\n" + "="*100)
print("MÉTHODES D'ÉQUILIBRAGE DISPONIBLES")
print("="*100)

print("""
1️⃣ UNDERSAMPLING (Supprimer des images)
   ✅ Avantages: Dataset plus petit, plus rapide à entraîner
   ❌ Inconvénients: Perte d'images, peut réduire la diversité
   
2️⃣ OVERSAMPLING (Dupliquer des images)
   ✅ Avantages: Pas de perte d'images
   ❌ Inconvénients: Dataset plus grand, risque de sur-apprentissage
   
3️⃣ DATA AUGMENTATION (Créer de nouvelles images via transformations)
   ✅ Avantages: Meilleure généralisation, pas de perte
   ❌ Inconvénients: Plus complexe, nécessite plus de calculs
   
4️⃣ CLASS WEIGHTS (Donner plus de poids aux classes rares)
   ✅ Avantages: Pas de modification du dataset, simple
   ❌ Inconvénients: Moins efficace que l'équilibrage réel
   
5️⃣ HYBRIDE (Combinaison des méthodes)
   ✅ Avantages: Meilleur compromis
   ❌ Inconvénients: Plus complexe
""")

# ============================================
# MÉTHODE 1: UNDERSAMPLING
# ============================================

def undersample_dataset(data_by_class, target_count='median'):
    """
    Réduit le nombre d'images des classes sur-représentées
    
    Args:
        target_count: 'min', 'median', 'mean', ou un nombre fixe
    """
    if target_count == 'min':
        target = min_count
    elif target_count == 'median':
        target = int(median_count)
    elif target_count == 'mean':
        target = int(mean_count)
    else:
        target = int(target_count)
    
    balanced_data = {}
    removed_count = 0
    
    for class_id, images in data_by_class.items():
        if len(images) > target:
            # Prendre aléatoirement 'target' images
            random.seed(42)
            selected = random.sample(images, target)
            balanced_data[class_id] = selected
            removed_count += len(images) - target
        else:
            # Garder toutes les images si classe sous-représentée
            balanced_data[class_id] = images
    
    return balanced_data, removed_count

# ============================================
# MÉTHODE 2: OVERSAMPLING
# ============================================

def oversample_dataset(data_by_class, target_count='median'):
    """
    Duplique les images des classes sous-représentées
    """
    if target_count == 'min':
        target = min_count
    elif target_count == 'median':
        target = int(median_count)
    elif target_count == 'mean':
        target = int(mean_count)
    else:
        target = int(target_count)
    
    balanced_data = {}
    added_count = 0
    
    for class_id, images in data_by_class.items():
        if len(images) < target:
            # Dupliquer jusqu'à atteindre target
            needed = target - len(images)
            # Dupliquer avec rotation aléatoire
            random.seed(42)
            duplicates = random.choices(images, k=needed)
            balanced_data[class_id] = images + duplicates
            added_count += needed
        else:
            balanced_data[class_id] = images
    
    return balanced_data, added_count

# ============================================
# MÉTHODE 3: ÉQUILIBRAGE INTELLIGENT
# ============================================

def smart_balance_dataset(data_by_class, target_count='median', max_ratio=1.5):
    """
    Équilibrage intelligent:
    - Undersampling pour classes très sur-représentées
    - Oversampling pour classes très sous-représentées
    - Garde intact les classes proches de la moyenne
    """
    if target_count == 'median':
        target = int(median_count)
    elif target_count == 'mean':
        target = int(mean_count)
    else:
        target = int(target_count)
    
    balanced_data = {}
    removed_count = 0
    added_count = 0
    
    for class_id, images in data_by_class.items():
        count = len(images)
        
        if count > target * max_ratio:
            # Classe sur-représentée → undersampling
            random.seed(42)
            selected = random.sample(images, target)
            balanced_data[class_id] = selected
            removed_count += count - target
        elif count < target / max_ratio:
            # Classe sous-représentée → oversampling
            needed = target - count
            random.seed(42)
            duplicates = random.choices(images, k=needed)
            balanced_data[class_id] = images + duplicates
            added_count += needed
        else:
            # Classe équilibrée → garder intact
            balanced_data[class_id] = images
    
    return balanced_data, removed_count, added_count

# ============================================
# SIMULATION DES MÉTHODES
# ============================================

print("\n" + "="*100)
print("SIMULATION DES MÉTHODES")
print("="*100)

# Méthode 1: Undersampling (médiane)
print("\n1️⃣ UNDERSAMPLING (target = médiane)")
balanced_under, removed = undersample_dataset(data_by_class, 'median')
new_counts_under = {cid: len(imgs) for cid, imgs in balanced_under.items()}
new_counts_list_under = list(new_counts_under.values())

print(f"   Images supprimées: {removed}")
print(f"   Nouveau total: {sum(new_counts_list_under)} images")
print(f"   Nouveau min: {min(new_counts_list_under)}")
print(f"   Nouveau max: {max(new_counts_list_under)}")
print(f"   Nouveau ratio: {max(new_counts_list_under)/min(new_counts_list_under):.2f}x")

# Méthode 2: Oversampling (médiane)
print("\n2️⃣ OVERSAMPLING (target = médiane)")
balanced_over, added = oversample_dataset(data_by_class, 'median')
new_counts_over = {cid: len(imgs) for cid, imgs in balanced_over.items()}
new_counts_list_over = list(new_counts_over.values())

print(f"   Images ajoutées: {added}")
print(f"   Nouveau total: {sum(new_counts_list_over)} images")
print(f"   Nouveau min: {min(new_counts_list_over)}")
print(f"   Nouveau max: {max(new_counts_list_over)}")
print(f"   Nouveau ratio: {max(new_counts_list_over)/min(new_counts_list_over):.2f}x")

# Méthode 3: Équilibrage intelligent
print("\n3️⃣ ÉQUILIBRAGE INTELLIGENT (target = médiane, max_ratio = 1.5)")
balanced_smart, removed_smart, added_smart = smart_balance_dataset(data_by_class, 'median', 1.5)
new_counts_smart = {cid: len(imgs) for cid, imgs in balanced_smart.items()}
new_counts_list_smart = list(new_counts_smart.values())

print(f"   Images supprimées: {removed_smart}")
print(f"   Images ajoutées: {added_smart}")
print(f"   Nouveau total: {sum(new_counts_list_smart)} images")
print(f"   Nouveau min: {min(new_counts_list_smart)}")
print(f"   Nouveau max: {max(new_counts_list_smart)}")
print(f"   Nouveau ratio: {max(new_counts_list_smart)/min(new_counts_list_smart):.2f}x")

# ============================================
# RECOMMANDATION
# ============================================

print("\n" + "="*100)
print("💡 RECOMMANDATION")
print("="*100)

print("""
Pour votre projet, je recommande :

✅ MÉTHODE 3 (Équilibrage intelligent) + CLASS WEIGHTS

Pourquoi ?
1. Équilibrage intelligent : Réduit les déséquilibres extrêmes sans perte majeure
2. Class weights : Compense les petits déséquilibres restants pendant l'entraînement
3. Data augmentation : Déjà activée dans votre pipeline (améliore la diversité)

Alternative si vous voulez garder toutes les images :
✅ CLASS WEIGHTS uniquement (déjà implémenté dans votre code)

⚠️ NE PAS utiliser uniquement undersampling : vous perdriez trop d'images
⚠️ NE PAS utiliser uniquement oversampling : risque de sur-apprentissage
""")

# ============================================
# EXPORT DES DONNÉES ÉQUILIBRÉES (optionnel)
# ============================================

print("\n" + "="*100)
print("EXPORT (optionnel)")
print("="*100)

print("""
Si vous voulez créer un nouveau dataset équilibré, vous pouvez :
1. Utiliser la méthode d'équilibrage intelligent
2. Créer un nouveau dossier avec les images sélectionnées
3. Mettre à jour les annotations

⚠️ ATTENTION : Cela modifiera votre dataset original !
   Assurez-vous d'avoir une sauvegarde avant.
""")

# Sauvegarder un rapport
output_file = project_root / "data" / "balance_analysis.txt"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("="*100 + "\n")
    f.write("ANALYSE D'ÉQUILIBRAGE DU DATASET\n")
    f.write("="*100 + "\n\n")
    
    f.write("DISTRIBUTION ACTUELLE:\n")
    f.write(f"  Total images: {total_images}\n")
    f.write(f"  Classes: {len(class_names)}\n")
    f.write(f"  Min: {min_count}, Max: {max_count}, Moyenne: {mean_count:.1f}\n")
    f.write(f"  Ratio max/min: {max_count/min_count:.2f}x\n\n")
    
    f.write("MÉTHODES TESTÉES:\n\n")
    
    f.write("1. UNDERSAMPLING:\n")
    f.write(f"   Images supprimées: {removed}\n")
    f.write(f"   Nouveau ratio: {max(new_counts_list_under)/min(new_counts_list_under):.2f}x\n\n")
    
    f.write("2. OVERSAMPLING:\n")
    f.write(f"   Images ajoutées: {added}\n")
    f.write(f"   Nouveau ratio: {max(new_counts_list_over)/min(new_counts_list_over):.2f}x\n\n")
    
    f.write("3. ÉQUILIBRAGE INTELLIGENT:\n")
    f.write(f"   Images supprimées: {removed_smart}\n")
    f.write(f"   Images ajoutées: {added_smart}\n")
    f.write(f"   Nouveau ratio: {max(new_counts_list_smart)/min(new_counts_list_smart):.2f}x\n\n")
    
    f.write("RECOMMANDATION:\n")
    f.write("Utiliser l'équilibrage intelligent + class weights\n")
    f.write("(Class weights déjà implémenté dans votre code)\n")

print(f"\n💾 Rapport sauvegardé: {output_file}")

print("\n" + "="*100)
print("✅ ANALYSE TERMINÉE")
print("="*100)










