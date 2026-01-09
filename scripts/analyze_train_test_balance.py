"""
Analyse l'équilibrage des classes entre TRAIN et TEST
Calcule le pourcentage de chaque classe dans train et test séparément
"""
import sys
from pathlib import Path
import scipy.io
import numpy as np
from collections import Counter
import csv

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import (
    CARS_TRAIN_ANNOS_PATH,
    CARS_TEST_ANNOS_PATH,
    CARS_META_PATH,
    TRAIN_DIR,
    TEST_DIR
)

print("="*100)
print("📊 ANALYSE D'ÉQUILIBRAGE TRAIN vs TEST - POURCENTAGES PAR CLASSE")
print("="*100)

# Charger les métadonnées (noms de classes)
print("\n📂 Chargement des métadonnées...")
if not CARS_META_PATH.exists():
    print(f"❌ Fichier métadonnées non trouvé: {CARS_META_PATH}")
    sys.exit(1)

meta = scipy.io.loadmat(CARS_META_PATH)
class_names = [name[0] for name in meta['class_names'][0]]
print(f"✅ {len(class_names)} noms de classes chargés")

# ============================================
# ANALYSE DU TRAIN
# ============================================
print("\n" + "="*100)
print("📂 ANALYSE DU TRAIN SET")
print("="*100)

if not CARS_TRAIN_ANNOS_PATH.exists():
    print(f"❌ Fichier annotations train non trouvé: {CARS_TRAIN_ANNOS_PATH}")
    sys.exit(1)

mat_train = scipy.io.loadmat(CARS_TRAIN_ANNOS_PATH)
annotations_train = mat_train['annotations'][0]

# Extraire les class IDs du train
class_ids_train = []
for ann in annotations_train:
    if 'class' in ann.dtype.names:
        class_id = ann['class'][0, 0] - 1  # -1 car classes commencent à 1
        class_ids_train.append(class_id)

class_counts_train = Counter(class_ids_train)
total_train = len(class_ids_train)

print(f"✅ {total_train} images dans le TRAIN")
print(f"✅ {len(class_counts_train)} classes trouvées dans le TRAIN")

# Calculer les pourcentages pour le train
train_stats = {}
for class_id in range(len(class_names)):
    count = class_counts_train.get(class_id, 0)
    percentage = (count / total_train * 100) if total_train > 0 else 0.0
    train_stats[class_id] = {
        'count': count,
        'percentage': percentage
    }

# ============================================
# ANALYSE DU TEST
# ============================================
print("\n" + "="*100)
print("📂 ANALYSE DU TEST SET")
print("="*100)

test_stats = {}
total_test = 0
test_has_labels = False

if CARS_TEST_ANNOS_PATH.exists():
    mat_test = scipy.io.loadmat(CARS_TEST_ANNOS_PATH)
    annotations_test = mat_test['annotations'][0]
    
    # Vérifier si le test a des labels
    if len(annotations_test) > 0:
        first_ann = annotations_test[0]
        test_has_labels = 'class' in first_ann.dtype.names
    
    if test_has_labels:
        print("✅ Le test set a des labels")
        
        # Extraire les class IDs du test
        class_ids_test = []
        for ann in annotations_test:
            if 'class' in ann.dtype.names:
                class_id = ann['class'][0, 0] - 1
                class_ids_test.append(class_id)
        
        class_counts_test = Counter(class_ids_test)
        total_test = len(class_ids_test)
        
        print(f"✅ {total_test} images dans le TEST")
        print(f"✅ {len(class_counts_test)} classes trouvées dans le TEST")
        
        # Calculer les pourcentages pour le test
        for class_id in range(len(class_names)):
            count = class_counts_test.get(class_id, 0)
            percentage = (count / total_test * 100) if total_test > 0 else 0.0
            test_stats[class_id] = {
                'count': count,
                'percentage': percentage
            }
    else:
        print("⚠️ Le test set Stanford Cars n'a PAS de labels (dataset de compétition)")
        print("   On ne peut pas analyser la distribution des classes dans le test")
        print("   On analysera seulement l'équilibrage dans le TRAIN")
else:
    print(f"⚠️ Fichier annotations test non trouvé: {CARS_TEST_ANNOS_PATH}")

# ============================================
# AFFICHAGE DES RÉSULTATS
# ============================================
print("\n" + "="*100)
print("📋 TOUTES LES CLASSES AVEC POURCENTAGES TRAIN (et TEST si disponible)")
print("="*100)

# En-tête du tableau
if test_has_labels:
    print(f"\n{'ID':<5} {'Classe':<55} {'Train':<12} {'% Train':<12} {'Test':<12} {'% Test':<12} {'Diff %':<12}")
    print("-" * 100)
else:
    print(f"\n{'ID':<5} {'Classe':<55} {'Train':<12} {'% Train':<12} {'Équilibre':<20}")
    print("-" * 100)

# Pourcentage idéal (si toutes les classes étaient équilibrées)
ideal_percentage = 100.0 / len(class_names)

# Créer la liste complète pour trier
all_classes_data = []
for class_id in range(len(class_names)):
    train_count = train_stats[class_id]['count']
    train_pct = train_stats[class_id]['percentage']
    
    if test_has_labels:
        test_count = test_stats[class_id]['count']
        test_pct = test_stats[class_id]['percentage']
        diff_pct = abs(train_pct - test_pct)
    else:
        test_count = 0
        test_pct = 0.0
        diff_pct = 0.0
    
    # Calculer l'écart par rapport à l'idéal
    deviation_from_ideal = abs(train_pct - ideal_percentage)
    
    all_classes_data.append({
        'class_id': class_id,
        'class_name': class_names[class_id],
        'train_count': train_count,
        'train_pct': train_pct,
        'test_count': test_count,
        'test_pct': test_pct,
        'diff_pct': diff_pct,
        'deviation_from_ideal': deviation_from_ideal
    })

# Trier par écart par rapport à l'idéal (pour voir les plus déséquilibrées)
all_classes_data_sorted = sorted(all_classes_data, key=lambda x: x['deviation_from_ideal'], reverse=True)

# Afficher toutes les classes
for data in all_classes_data:
    class_id = data['class_id']
    class_name = data['class_name']
    train_count = data['train_count']
    train_pct = data['train_pct']
    
    if test_has_labels:
        test_count = data['test_count']
        test_pct = data['test_pct']
        diff_pct = data['diff_pct']
        print(f"{class_id:<5} {class_name:<55} {train_count:<12} {train_pct:>6.2f}%     {test_count:<12} {test_pct:>6.2f}%     {diff_pct:>6.2f}%")
    else:
        # Indicateur visuel d'équilibrage
        if abs(train_pct - ideal_percentage) < 0.1:
            balance_indicator = "✅ Équilibré"
        elif abs(train_pct - ideal_percentage) < 0.2:
            balance_indicator = "⚠️ Légèrement déséquilibré"
        else:
            balance_indicator = "❌ Déséquilibré"
        
        print(f"{class_id:<5} {class_name:<55} {train_count:<12} {train_pct:>6.2f}%     {balance_indicator:<20}")

# ============================================
# STATISTIQUES GLOBALES
# ============================================
print("\n" + "="*100)
print("📊 STATISTIQUES GLOBALES")
print("="*100)

train_percentages = [data['train_pct'] for data in all_classes_data]
ideal_pct = 100.0 / len(class_names)

print(f"\n📈 TRAIN SET:")
print(f"   Total images: {total_train}")
print(f"   Nombre de classes: {len(class_names)}")
print(f"   Pourcentage idéal par classe: {ideal_pct:.2f}% (si parfaitement équilibré)")
print(f"   Pourcentage moyen réel: {np.mean(train_percentages):.2f}%")
print(f"   Pourcentage min: {min(train_percentages):.2f}%")
print(f"   Pourcentage max: {max(train_percentages):.2f}%")
print(f"   Écart-type: {np.std(train_percentages):.2f}%")

# Calculer combien de classes sont proches de l'idéal
close_to_ideal = sum(1 for pct in train_percentages if abs(pct - ideal_pct) < 0.1)
print(f"\n   Classes proches de l'idéal (±0.1%): {close_to_ideal}/{len(class_names)} ({close_to_ideal/len(class_names)*100:.1f}%)")

if test_has_labels:
    test_percentages = [data['test_pct'] for data in all_classes_data]
    print(f"\n📈 TEST SET:")
    print(f"   Total images: {total_test}")
    print(f"   Pourcentage moyen réel: {np.mean(test_percentages):.2f}%")
    print(f"   Pourcentage min: {min(test_percentages):.2f}%")
    print(f"   Pourcentage max: {max(test_percentages):.2f}%")
    print(f"   Écart-type: {np.std(test_percentages):.2f}%")
    
    # Comparaison train vs test
    print(f"\n📊 COMPARAISON TRAIN vs TEST:")
    diffs = [data['diff_pct'] for data in all_classes_data]
    print(f"   Différence moyenne: {np.mean(diffs):.2f}%")
    print(f"   Différence max: {max(diffs):.2f}%")
    print(f"   Classes avec différence > 0.2%: {sum(1 for d in diffs if d > 0.2)}/{len(class_names)}")

# ============================================
# CLASSES LES PLUS/MOINS DÉSÉQUILIBRÉES
# ============================================
print("\n" + "="*100)
print("🔻 TOP 20 CLASSES LES PLUS DÉSÉQUILIBRÉES (écart par rapport à l'idéal)")
print("="*100)
print(f"{'ID':<5} {'Classe':<55} {'% Train':<12} {'Idéal':<12} {'Écart':<12}")
print("-" * 100)

for data in all_classes_data_sorted[:20]:
    print(f"{data['class_id']:<5} {data['class_name']:<55} {data['train_pct']:>6.2f}%     {ideal_pct:>6.2f}%     {data['deviation_from_ideal']:>6.2f}%")

# ============================================
# SAUVEGARDE EN CSV
# ============================================
output_csv = project_root / "data" / "train_test_balance_analysis.csv"
print(f"\n💾 Sauvegarde dans: {output_csv}")

with open(output_csv, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    
    if test_has_labels:
        writer.writerow(['Class ID', 'Class Name', 'Train Count', 'Train %', 'Test Count', 'Test %', 'Difference %', 'Deviation from Ideal %'])
    else:
        writer.writerow(['Class ID', 'Class Name', 'Train Count', 'Train %', 'Ideal %', 'Deviation from Ideal %'])
    
    for data in sorted(all_classes_data, key=lambda x: x['class_id']):
        if test_has_labels:
            writer.writerow([
                data['class_id'],
                data['class_name'],
                data['train_count'],
                f"{data['train_pct']:.2f}",
                data['test_count'],
                f"{data['test_pct']:.2f}",
                f"{data['diff_pct']:.2f}",
                f"{data['deviation_from_ideal']:.2f}"
            ])
        else:
            writer.writerow([
                data['class_id'],
                data['class_name'],
                data['train_count'],
                f"{data['train_pct']:.2f}",
                f"{ideal_pct:.2f}",
                f"{data['deviation_from_ideal']:.2f}"
            ])

print(f"✅ Fichier CSV sauvegardé avec {len(all_classes_data)} classes")

print("\n" + "="*100)
print("✅ ANALYSE TERMINÉE")
print("="*100)
print(f"\n💡 Interprétation:")
print(f"   - Pourcentage idéal: {ideal_pct:.2f}% par classe (si parfaitement équilibré)")
print(f"   - Plus l'écart est grand, plus la classe est déséquilibrée")
if test_has_labels:
    print(f"   - La colonne 'Différence %' montre l'écart entre train et test")
    print(f"   - Si la différence est grande, le train et test ne sont pas équilibrés de la même façon")










