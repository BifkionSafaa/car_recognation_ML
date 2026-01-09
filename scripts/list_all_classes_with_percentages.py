"""
Script pour lister toutes les classes du dataset Stanford Cars
avec leur nombre d'images et leur pourcentage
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

from src.config import CARS_TRAIN_ANNOS_PATH, CARS_META_PATH

print("="*80)
print("📊 LISTE COMPLÈTE DES CLASSES DU DATASET STANFORD CARS")
print("="*80)

# Charger les métadonnées (noms de classes)
print("\n📂 Chargement des métadonnées...")
if not CARS_META_PATH.exists():
    print(f"❌ Fichier métadonnées non trouvé: {CARS_META_PATH}")
    sys.exit(1)

meta = scipy.io.loadmat(CARS_META_PATH)
class_names = [name[0] for name in meta['class_names'][0]]
print(f"✅ {len(class_names)} noms de classes chargés")

# Charger les annotations train
print("\n📂 Chargement des annotations train...")
if not CARS_TRAIN_ANNOS_PATH.exists():
    print(f"❌ Fichier annotations non trouvé: {CARS_TRAIN_ANNOS_PATH}")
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

print(f"✅ {total_images} images chargées")
print(f"✅ {len(class_counts)} classes trouvées")

# Calculer les pourcentages
class_stats = []
for class_id in range(len(class_names)):
    count = class_counts.get(class_id, 0)
    percentage = (count / total_images * 100) if total_images > 0 else 0.0
    class_stats.append({
        'class_id': class_id,
        'class_name': class_names[class_id],
        'count': count,
        'percentage': percentage
    })

# Trier par nombre d'images (décroissant)
class_stats_sorted = sorted(class_stats, key=lambda x: x['count'], reverse=True)

# Afficher les résultats
print("\n" + "="*80)
print("📋 TOUTES LES CLASSES AVEC LEUR POURCENTAGE")
print("="*80)
print(f"\n{'ID':<5} {'Classe':<60} {'Images':<10} {'Pourcentage':<12}")
print("-" * 80)

for stat in class_stats_sorted:
    class_id = stat['class_id']
    class_name = stat['class_name']
    count = stat['count']
    percentage = stat['percentage']
    
    print(f"{class_id:<5} {class_name:<60} {count:<10} {percentage:>6.2f}%")

# Statistiques globales
print("\n" + "="*80)
print("📊 STATISTIQUES GLOBALES")
print("="*80)

counts = [stat['count'] for stat in class_stats]
min_count = min(counts)
max_count = max(counts)
mean_count = np.mean(counts)
median_count = np.median(counts)
std_count = np.std(counts)

print(f"\nTotal images: {total_images}")
print(f"Nombre de classes: {len(class_names)}")
print(f"Images par classe:")
print(f"  - Minimum: {min_count} images ({min_count/total_images*100:.2f}%)")
print(f"  - Maximum: {max_count} images ({max_count/total_images*100:.2f}%)")
print(f"  - Moyenne: {mean_count:.1f} images ({mean_count/total_images*100:.2f}%)")
print(f"  - Médiane: {median_count:.1f} images ({median_count/total_images*100:.2f}%)")
print(f"  - Écart-type: {std_count:.1f} images")
print(f"  - Ratio max/min: {max_count/min_count:.2f}x")

# Classes avec 0 images (ne devraient pas exister)
classes_with_zero = [stat for stat in class_stats if stat['count'] == 0]
if classes_with_zero:
    print(f"\n⚠️ Classes sans images: {len(classes_with_zero)}")
    for stat in classes_with_zero[:10]:  # Afficher les 10 premières
        print(f"   - {stat['class_id']}: {stat['class_name']}")

# Sauvegarder en CSV
output_csv = project_root / "data" / "classes_distribution.csv"
print(f"\n💾 Sauvegarde dans: {output_csv}")

with open(output_csv, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Class ID', 'Class Name', 'Number of Images', 'Percentage (%)'])
    
    for stat in sorted(class_stats, key=lambda x: x['class_id']):
        writer.writerow([
            stat['class_id'],
            stat['class_name'],
            stat['count'],
            f"{stat['percentage']:.2f}"
        ])

print(f"✅ Fichier CSV sauvegardé avec {len(class_stats)} classes")

# Sauvegarder aussi un résumé trié par pourcentage
output_csv_sorted = project_root / "data" / "classes_distribution_sorted.csv"
print(f"💾 Sauvegarde version triée: {output_csv_sorted}")

with open(output_csv_sorted, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Class ID', 'Class Name', 'Number of Images', 'Percentage (%)'])
    
    for stat in class_stats_sorted:
        writer.writerow([
            stat['class_id'],
            stat['class_name'],
            stat['count'],
            f"{stat['percentage']:.2f}"
        ])

print(f"✅ Fichier CSV trié sauvegardé")

# Afficher les 20 classes les plus/moins représentées
print("\n" + "="*80)
print("🔺 TOP 20 CLASSES LES PLUS REPRÉSENTÉES")
print("="*80)
print(f"{'ID':<5} {'Classe':<60} {'Images':<10} {'Pourcentage':<12}")
print("-" * 80)

for stat in class_stats_sorted[:20]:
    print(f"{stat['class_id']:<5} {stat['class_name']:<60} {stat['count']:<10} {stat['percentage']:>6.2f}%")

print("\n" + "="*80)
print("🔻 TOP 20 CLASSES LES MOINS REPRÉSENTÉES")
print("="*80)
print(f"{'ID':<5} {'Classe':<60} {'Images':<10} {'Pourcentage':<12}")
print("-" * 80)

for stat in class_stats_sorted[-20:][::-1]:
    print(f"{stat['class_id']:<5} {stat['class_name']:<60} {stat['count']:<10} {stat['percentage']:>6.2f}%")

print("\n" + "="*80)
print("✅ ANALYSE TERMINÉE")
print("="*80)
print(f"\n📁 Fichiers générés:")
print(f"   - {output_csv}")
print(f"   - {output_csv_sorted}")










