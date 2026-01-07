"""
Analyse l'équilibrage du dataset Stanford Cars
Vérifie si toutes les classes ont la même distribution dans train et test
"""
import sys
from pathlib import Path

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
import scipy.io
import numpy as np
from collections import Counter
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif pour éviter les erreurs
import matplotlib.pyplot as plt
import seaborn as sns

def load_annotations(annos_path, images_dir):
    """Charge les annotations Stanford Cars"""
    print(f"📂 Chargement des annotations: {annos_path.name}")
    
    if not annos_path.exists():
        print(f"❌ Fichier non trouvé: {annos_path}")
        return None
    
    mat = scipy.io.loadmat(annos_path)
    annotations = mat['annotations'][0]
    
    data = []
    for ann in annotations:
        filename = ann['fname'][0]
        # Pour test, il n'y a pas de 'class', on utilise -1
        if 'class' in ann.dtype.names:
            class_id = ann['class'][0, 0] - 1  # -1 car classes commencent à 1
        else:
            class_id = -1  # Pas de label pour test
        
        image_path = images_dir / filename
        if image_path.exists():
            data.append({
                'filename': filename,
                'class_id': class_id,
                'image_path': image_path
            })
    
    print(f"✅ {len(data)} annotations chargées")
    return data

def analyze_class_distribution(data, dataset_name):
    """Analyse la distribution des classes"""
    if data is None or len(data) == 0:
        return None
    
    # Compter les classes
    class_counts = Counter([item['class_id'] for item in data if item['class_id'] >= 0])
    
    total_images = len([item for item in data if item['class_id'] >= 0])
    num_classes = len(class_counts)
    
    print(f"\n📊 Analyse de {dataset_name}:")
    print(f"   Total images: {total_images}")
    print(f"   Nombre de classes: {num_classes}")
    
    # Statistiques
    counts = list(class_counts.values())
    min_count = min(counts)
    max_count = max(counts)
    mean_count = np.mean(counts)
    std_count = np.std(counts)
    
    print(f"\n   Distribution des classes:")
    print(f"   - Minimum: {min_count} images/classe")
    print(f"   - Maximum: {max_count} images/classe")
    print(f"   - Moyenne: {mean_count:.1f} images/classe")
    print(f"   - Écart-type: {std_count:.1f}")
    print(f"   - Ratio max/min: {max_count/min_count:.2f}x")
    
    # Classes déséquilibrées
    threshold_low = mean_count - std_count
    threshold_high = mean_count + std_count
    
    unbalanced_low = [cls for cls, count in class_counts.items() if count < threshold_low]
    unbalanced_high = [cls for cls, count in class_counts.items() if count > threshold_high]
    
    print(f"\n   ⚠️ Classes déséquilibrées:")
    print(f"   - Classes avec peu d'images (< {threshold_low:.1f}): {len(unbalanced_low)}")
    print(f"   - Classes avec beaucoup d'images (> {threshold_high:.1f}): {len(unbalanced_high)}")
    
    return {
        'class_counts': class_counts,
        'total_images': total_images,
        'num_classes': num_classes,
        'min_count': min_count,
        'max_count': max_count,
        'mean_count': mean_count,
        'std_count': std_count,
        'unbalanced_low': unbalanced_low,
        'unbalanced_high': unbalanced_high
    }

def compare_train_test(train_stats, test_stats):
    """Compare les distributions train et test"""
    if train_stats is None or test_stats is None:
        print("\n❌ Impossible de comparer (données manquantes)")
        return
    
    print("\n" + "="*60)
    print("🔍 COMPARAISON TRAIN vs TEST")
    print("="*60)
    
    # Comparer les moyennes
    train_mean = train_stats['mean_count']
    test_mean = test_stats['mean_count']
    
    print(f"\n📈 Moyenne d'images par classe:")
    print(f"   Train: {train_mean:.1f} images/classe")
    print(f"   Test:  {test_mean:.1f} images/classe")
    print(f"   Différence: {abs(train_mean - test_mean):.1f} images")
    
    # Vérifier si les classes sont présentes dans les deux sets
    train_classes = set(train_stats['class_counts'].keys())
    test_classes = set(test_stats['class_counts'].keys())
    
    # Note: test n'a pas de labels, donc on ne peut pas comparer directement
    print(f"\n⚠️ Note: Le set de test Stanford Cars n'a pas de labels.")
    print(f"   On ne peut pas comparer directement les distributions de classes.")
    print(f"   On peut seulement vérifier que le train est équilibré.")
    
    # Vérifier l'équilibrage du train
    train_counts = train_stats['class_counts']
    train_min = train_stats['min_count']
    train_max = train_stats['max_count']
    train_ratio = train_max / train_min if train_min > 0 else float('inf')
    
    print(f"\n📊 Équilibrage du TRAIN:")
    print(f"   Ratio max/min: {train_ratio:.2f}x")
    
    if train_ratio > 3.0:
        print(f"   ⚠️ DÉSÉQUILIBRÉ: Certaines classes ont {train_ratio:.1f}x plus d'images que d'autres")
        print(f"   → Cela peut causer des problèmes d'entraînement")
    elif train_ratio > 2.0:
        print(f"   ⚠️ LÉGÈREMENT DÉSÉQUILIBRÉ: Ratio {train_ratio:.1f}x")
        print(f"   → Peut être acceptable, mais à surveiller")
    else:
        print(f"   ✅ RELATIVEMENT ÉQUILIBRÉ: Ratio {train_ratio:.1f}x")
        print(f"   → Distribution acceptable")

def plot_distribution(stats, dataset_name, save_path=None):
    """Affiche un graphique de la distribution"""
    if stats is None:
        return
    
    class_counts = stats['class_counts']
    counts = sorted(class_counts.values())
    
    plt.figure(figsize=(12, 6))
    
    # Histogramme
    plt.subplot(1, 2, 1)
    plt.hist(counts, bins=30, edgecolor='black', alpha=0.7)
    plt.axvline(stats['mean_count'], color='red', linestyle='--', 
                label=f'Moyenne: {stats["mean_count"]:.1f}')
    plt.xlabel('Nombre d\'images par classe')
    plt.ylabel('Nombre de classes')
    plt.title(f'Distribution des classes - {dataset_name}')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Box plot
    plt.subplot(1, 2, 2)
    plt.boxplot(counts, vert=True)
    plt.ylabel('Nombre d\'images par classe')
    plt.title(f'Box Plot - {dataset_name}')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\n💾 Graphique sauvegardé: {save_path}")
    
    # Ne pas afficher interactivement (pour éviter les erreurs en ligne de commande)
    plt.close()

def main():
    """Fonction principale"""
    print("="*60)
    print("🔍 ANALYSE D'ÉQUILIBRAGE DU DATASET STANFORD CARS")
    print("="*60)
    
    # Charger les métadonnées (noms de classes)
    print("\n📂 Chargement des métadonnées...")
    if CARS_META_PATH.exists():
        meta = scipy.io.loadmat(CARS_META_PATH)
        class_names = [name[0] for name in meta['class_names'][0]]
        print(f"✅ {len(class_names)} noms de classes chargés")
    else:
        print("⚠️ Métadonnées non trouvées")
        class_names = [f"Class {i}" for i in range(196)]
    
    # Charger les annotations train
    train_data = load_annotations(CARS_TRAIN_ANNOS_PATH, TRAIN_DIR)
    train_stats = analyze_class_distribution(train_data, "TRAIN")
    
    # Charger les annotations test (sans labels)
    print("\n" + "-"*60)
    test_data = load_annotations(CARS_TEST_ANNOS_PATH, TEST_DIR)
    if test_data:
        print(f"\n📊 Test set: {len(test_data)} images (sans labels)")
        print("   ⚠️ Le test set n'a pas de labels, on ne peut pas analyser sa distribution")
    
    # Comparer
    compare_train_test(train_stats, None)
    
    # Afficher les graphiques
    if train_stats:
        print("\n📊 Génération des graphiques...")
        plot_distribution(train_stats, "TRAIN", 
                         save_path=project_root / "data" / "dataset_balance_analysis.png")
    
    # Résumé des classes les plus/moins représentées
    if train_stats:
        print("\n" + "="*60)
        print("📋 TOP 10 CLASSES LES PLUS/MOINS REPRÉSENTÉES (TRAIN)")
        print("="*60)
        
        class_counts = train_stats['class_counts']
        sorted_classes = sorted(class_counts.items(), key=lambda x: x[1])
        
        print("\n🔻 10 classes avec le MOINS d'images:")
        for i, (class_id, count) in enumerate(sorted_classes[:10], 1):
            class_name = class_names[class_id] if class_id < len(class_names) else f"Class {class_id}"
            print(f"   {i:2d}. {class_name:50s} → {count:3d} images")
        
        print("\n🔺 10 classes avec le PLUS d'images:")
        for i, (class_id, count) in enumerate(sorted_classes[-10:][::-1], 1):
            class_name = class_names[class_id] if class_id < len(class_names) else f"Class {class_id}"
            print(f"   {i:2d}. {class_name:50s} → {count:3d} images")
    
    print("\n" + "="*60)
    print("✅ ANALYSE TERMINÉE")
    print("="*60)

if __name__ == "__main__":
    main()

