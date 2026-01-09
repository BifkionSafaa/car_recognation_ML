"""
Script simplifié pour analyser les pourcentages de chaque classe dans TRAIN et TEST
"""
import sys
from pathlib import Path
import scipy.io
import numpy as np
from collections import Counter

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import CARS_TRAIN_ANNOS_PATH, CARS_TEST_ANNOS_PATH, CARS_META_PATH

print("="*100)
print("ANALYSE POURCENTAGES PAR CLASSE - TRAIN vs TEST")
print("="*100)

# Charger les noms de classes
meta = scipy.io.loadmat(CARS_META_PATH)
class_names = [name[0] for name in meta['class_names'][0]]
ideal_percentage = 100.0 / len(class_names)

print(f"\nNombre total de classes: {len(class_names)}")
print(f"Pourcentage idéal par classe (si équilibré): {ideal_percentage:.2f}%")
print(f"(Exemple: si 3 classes → 33.33% chacune)")

# ANALYSE TRAIN
print("\n" + "="*100)
print("TRAIN SET")
print("="*100)

mat_train = scipy.io.loadmat(CARS_TRAIN_ANNOS_PATH)
annotations_train = mat_train['annotations'][0]

class_ids_train = []
for ann in annotations_train:
    if 'class' in ann.dtype.names:
        class_id = ann['class'][0, 0] - 1
        class_ids_train.append(class_id)

class_counts_train = Counter(class_ids_train)
total_train = len(class_ids_train)

print(f"Total images TRAIN: {total_train}")
print(f"Classes trouvées: {len(class_counts_train)}")

# ANALYSE TEST
print("\n" + "="*100)
print("TEST SET")
print("="*100)

mat_test = scipy.io.loadmat(CARS_TEST_ANNOS_PATH)
annotations_test = mat_test['annotations'][0]

# Vérifier si test a des labels
first_ann = annotations_test[0]
has_labels = 'class' in first_ann.dtype.names

if has_labels:
    print("✅ Le test a des labels")
    class_ids_test = []
    for ann in annotations_test:
        if 'class' in ann.dtype.names:
            class_id = ann['class'][0, 0] - 1
            class_ids_test.append(class_id)
    
    class_counts_test = Counter(class_ids_test)
    total_test = len(class_ids_test)
    print(f"Total images TEST: {total_test}")
    print(f"Classes trouvées: {len(class_counts_test)}")
else:
    print("⚠️ Le test n'a PAS de labels (dataset de compétition Stanford Cars)")
    print("   On ne peut analyser que le TRAIN")

# AFFICHAGE
print("\n" + "="*100)
print("TOUTES LES CLASSES AVEC POURCENTAGES")
print("="*100)

if has_labels:
    print(f"\n{'ID':<5} {'Classe':<50} {'Train %':<12} {'Test %':<12} {'Idéal %':<12} {'Écart Train':<15}")
    print("-" * 100)
else:
    print(f"\n{'ID':<5} {'Classe':<50} {'Train %':<12} {'Idéal %':<12} {'Écart':<15}")
    print("-" * 100)

for class_id in range(len(class_names)):
    train_count = class_counts_train.get(class_id, 0)
    train_pct = (train_count / total_train * 100) if total_train > 0 else 0.0
    train_deviation = abs(train_pct - ideal_percentage)
    
    if has_labels:
        test_count = class_counts_test.get(class_id, 0)
        test_pct = (test_count / total_test * 100) if total_test > 0 else 0.0
        print(f"{class_id:<5} {class_names[class_id]:<50} {train_pct:>6.2f}%     {test_pct:>6.2f}%     {ideal_percentage:>6.2f}%     {train_deviation:>6.2f}%")
    else:
        print(f"{class_id:<5} {class_names[class_id]:<50} {train_pct:>6.2f}%     {ideal_percentage:>6.2f}%     {train_deviation:>6.2f}%")

# STATISTIQUES
print("\n" + "="*100)
print("STATISTIQUES")
print("="*100)

train_pcts = [(class_counts_train.get(i, 0) / total_train * 100) for i in range(len(class_names))]

print(f"\nTRAIN:")
print(f"  Pourcentage moyen: {np.mean(train_pcts):.2f}%")
print(f"  Pourcentage min: {min(train_pcts):.2f}%")
print(f"  Pourcentage max: {max(train_pcts):.2f}%")
print(f"  Écart-type: {np.std(train_pcts):.2f}%")
print(f"  Idéal: {ideal_percentage:.2f}%")

deviations = [abs(pct - ideal_percentage) for pct in train_pcts]
print(f"\nÉcarts par rapport à l'idéal:")
print(f"  Écart moyen: {np.mean(deviations):.2f}%")
print(f"  Écart max: {max(deviations):.2f}%")
print(f"  Classes proches de l'idéal (±0.1%): {sum(1 for d in deviations if d < 0.1)}/{len(class_names)}")

if has_labels:
    test_pcts = [(class_counts_test.get(i, 0) / total_test * 100) for i in range(len(class_names))]
    print(f"\nTEST:")
    print(f"  Pourcentage moyen: {np.mean(test_pcts):.2f}%")
    print(f"  Pourcentage min: {min(test_pcts):.2f}%")
    print(f"  Pourcentage max: {max(test_pcts):.2f}%")
    
    diffs = [abs(train_pcts[i] - test_pcts[i]) for i in range(len(class_names))]
    print(f"\nDifférences TRAIN vs TEST:")
    print(f"  Différence moyenne: {np.mean(diffs):.2f}%")
    print(f"  Différence max: {max(diffs):.2f}%")

print("\n" + "="*100)
print("✅ TERMINÉ")
print("="*100)










