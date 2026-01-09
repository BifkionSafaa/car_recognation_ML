"""
Vérifie si le split train/validation est équilibré (stratifié)
Chaque classe doit avoir le même pourcentage dans train et validation
"""
import sys
from pathlib import Path
import scipy.io
import numpy as np
from collections import Counter
import random

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import CARS_TRAIN_ANNOS_PATH, CARS_META_PATH, TRAIN_DIR

print("="*100)
print("VÉRIFICATION DE L'ÉQUILIBRAGE TRAIN/VALIDATION")
print("="*100)

# Charger les métadonnées
meta = scipy.io.loadmat(CARS_META_PATH)
class_names = [name[0] for name in meta['class_names'][0]]
ideal_pct = 100.0 / len(class_names)

# Charger les annotations train
print("\n📂 Chargement des annotations train...")
mat_train = scipy.io.loadmat(CARS_TRAIN_ANNOS_PATH)
annotations_train = mat_train['annotations'][0]

# Organiser les données par classe
data_by_class = {}
for ann in annotations_train:
    if 'class' in ann.dtype.names:
        class_id = ann['class'][0, 0] - 1
        filename = ann['fname'][0]
        
        if class_id not in data_by_class:
            data_by_class[class_id] = []
        data_by_class[class_id].append({
            'filename': filename,
            'class_id': class_id
        })

total_images = sum(len(images) for images in data_by_class.values())
print(f"✅ {total_images} images chargées")
print(f"✅ {len(data_by_class)} classes trouvées")

# Simuler le split train/validation (80/20) comme dans le notebook
print("\n" + "="*100)
print("SIMULATION DU SPLIT TRAIN/VALIDATION (80/20)")
print("="*100)

# Option 1: Split aléatoire global (comme actuellement dans le notebook)
print("\n1️⃣ SPLIT ALÉATOIRE GLOBAL (méthode actuelle)")
print("-" * 100)

# Mélanger toutes les images ensemble
all_data = []
for class_id, images in data_by_class.items():
    for img in images:
        all_data.append(img)

random.seed(42)  # Même seed que dans le notebook
random.shuffle(all_data)

split_idx = int(len(all_data) * 0.8)
train_data_global = all_data[:split_idx]
val_data_global = all_data[split_idx:]

# Compter par classe
train_counts_global = Counter([item['class_id'] for item in train_data_global])
val_counts_global = Counter([item['class_id'] for item in val_data_global])

total_train_global = len(train_data_global)
total_val_global = len(val_data_global)

print(f"Train: {total_train_global} images ({total_train_global/total_images*100:.1f}%)")
print(f"Validation: {total_val_global} images ({total_val_global/total_images*100:.1f}%)")

# Calculer les pourcentages par classe
diffs_global = []
for class_id in range(len(class_names)):
    train_count = train_counts_global.get(class_id, 0)
    val_count = val_counts_global.get(class_id, 0)
    
    train_pct = (train_count / total_train_global * 100) if total_train_global > 0 else 0
    val_pct = (val_count / total_val_global * 100) if total_val_global > 0 else 0
    
    # Pourcentage idéal dans chaque set (devrait être le même)
    ideal_train_pct = (train_count + val_count) / total_images * 100 if total_images > 0 else 0
    ideal_val_pct = ideal_train_pct  # Devrait être le même
    
    diff = abs(train_pct - val_pct)
    diffs_global.append({
        'class_id': class_id,
        'train_pct': train_pct,
        'val_pct': val_pct,
        'diff': diff,
        'ideal_pct': ideal_train_pct
    })

avg_diff_global = np.mean([d['diff'] for d in diffs_global])
max_diff_global = max([d['diff'] for d in diffs_global])

print(f"\n📊 Résultats du split aléatoire global:")
print(f"   Différence moyenne train/val: {avg_diff_global:.2f}%")
print(f"   Différence max train/val: {max_diff_global:.2f}%")
print(f"   Classes avec différence > 0.2%: {sum(1 for d in diffs_global if d['diff'] > 0.2)}/{len(class_names)}")

# Option 2: Split stratifié (par classe)
print("\n2️⃣ SPLIT STRATIFIÉ (méthode recommandée)")
print("-" * 100)

train_data_stratified = []
val_data_stratified = []

# Pour chaque classe, faire un split 80/20
for class_id in sorted(data_by_class.keys()):
    class_images = data_by_class[class_id]
    random.seed(42)  # Même seed pour reproductibilité
    random.shuffle(class_images)
    
    split_idx_class = int(len(class_images) * 0.8)
    train_data_stratified.extend(class_images[:split_idx_class])
    val_data_stratified.extend(class_images[split_idx_class:])

train_counts_stratified = Counter([item['class_id'] for item in train_data_stratified])
val_counts_stratified = Counter([item['class_id'] for item in val_data_stratified])

total_train_stratified = len(train_data_stratified)
total_val_stratified = len(val_data_stratified)

print(f"Train: {total_train_stratified} images ({total_train_stratified/total_images*100:.1f}%)")
print(f"Validation: {total_val_stratified} images ({total_val_stratified/total_images*100:.1f}%)")

# Calculer les pourcentages par classe
diffs_stratified = []
for class_id in range(len(class_names)):
    train_count = train_counts_stratified.get(class_id, 0)
    val_count = val_counts_stratified.get(class_id, 0)
    
    train_pct = (train_count / total_train_stratified * 100) if total_train_stratified > 0 else 0
    val_pct = (val_count / total_val_stratified * 100) if total_val_stratified > 0 else 0
    
    # Pourcentage idéal (devrait être le même dans train et val)
    total_class_images = train_count + val_count
    ideal_pct = (total_class_images / total_images * 100) if total_images > 0 else 0
    
    diff = abs(train_pct - val_pct)
    diffs_stratified.append({
        'class_id': class_id,
        'train_pct': train_pct,
        'val_pct': val_pct,
        'diff': diff,
        'ideal_pct': ideal_pct,
        'train_count': train_count,
        'val_count': val_count,
        'total_class': total_class_images
    })

avg_diff_stratified = np.mean([d['diff'] for d in diffs_stratified])
max_diff_stratified = max([d['diff'] for d in diffs_stratified])

print(f"\n📊 Résultats du split stratifié:")
print(f"   Différence moyenne train/val: {avg_diff_stratified:.2f}%")
print(f"   Différence max train/val: {max_diff_stratified:.2f}%")
print(f"   Classes avec différence > 0.1%: {sum(1 for d in diffs_stratified if d['diff'] > 0.1)}/{len(class_names)}")
print(f"   Classes avec différence > 0.2%: {sum(1 for d in diffs_stratified if d['diff'] > 0.2)}/{len(class_names)}")

# Comparaison
print("\n" + "="*100)
print("COMPARAISON DES DEUX MÉTHODES")
print("="*100)

print(f"\nSplit aléatoire global:")
print(f"  ⚠️ Différence moyenne: {avg_diff_global:.2f}%")
print(f"  ⚠️ Différence max: {max_diff_global:.2f}%")
print(f"  → Peut créer un déséquilibre entre train et validation")

print(f"\nSplit stratifié:")
print(f"  ✅ Différence moyenne: {avg_diff_stratified:.2f}%")
print(f"  ✅ Différence max: {max_diff_stratified:.2f}%")
print(f"  → Garantit que chaque classe a le même pourcentage dans train et validation")

# Afficher les classes les plus déséquilibrées (méthode globale)
print("\n" + "="*100)
print("TOP 10 CLASSES LES PLUS DÉSÉQUILIBRÉES (split aléatoire global)")
print("="*100)
print(f"{'ID':<5} {'Classe':<50} {'Train %':<12} {'Val %':<12} {'Diff':<12}")
print("-" * 100)

diffs_global_sorted = sorted(diffs_global, key=lambda x: x['diff'], reverse=True)
for d in diffs_global_sorted[:10]:
    class_id = d['class_id']
    print(f"{class_id:<5} {class_names[class_id]:<50} {d['train_pct']:>6.2f}%     {d['val_pct']:>6.2f}%     {d['diff']:>6.2f}%")

# Sauvegarder le rapport
output_file = project_root / "data" / "validation_balance_report.txt"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("="*100 + "\n")
    f.write("RAPPORT: ÉQUILIBRAGE TRAIN/VALIDATION\n")
    f.write("="*100 + "\n\n")
    
    f.write("RECOMMANDATION:\n")
    f.write("Pour garantir la justice (même distribution dans train et validation),\n")
    f.write("il faut utiliser un SPLIT STRATIFIÉ par classe.\n\n")
    
    f.write("Méthode actuelle (split aléatoire global):\n")
    f.write(f"  Différence moyenne: {avg_diff_global:.2f}%\n")
    f.write(f"  Différence max: {max_diff_global:.2f}%\n\n")
    
    f.write("Méthode recommandée (split stratifié):\n")
    f.write(f"  Différence moyenne: {avg_diff_stratified:.2f}%\n")
    f.write(f"  Différence max: {max_diff_stratified:.2f}%\n\n")
    
    f.write("="*100 + "\n")
    f.write("TOUTES LES CLASSES - COMPARAISON TRAIN/VALIDATION\n")
    f.write("="*100 + "\n\n")
    
    f.write(f"{'ID':<5} {'Classe':<50} {'Train %':<12} {'Val %':<12} {'Diff':<12} {'Idéal %':<12}\n")
    f.write("-" * 100 + "\n")
    
    for d in sorted(diffs_stratified, key=lambda x: x['class_id']):
        f.write(f"{d['class_id']:<5} {class_names[d['class_id']]:<50} {d['train_pct']:>6.2f}%     {d['val_pct']:>6.2f}%     {d['diff']:>6.2f}%     {d['ideal_pct']:>6.2f}%\n")

print(f"\n💾 Rapport sauvegardé: {output_file}")

print("\n" + "="*100)
print("✅ ANALYSE TERMINÉE")
print("="*100)
print("\n💡 RECOMMANDATION:")
print("   Utilisez un SPLIT STRATIFIÉ pour garantir que chaque classe")
print("   a le même pourcentage dans train et validation (justice)")










