"""
Script pour diagnostiquer et corriger les problèmes d'entraînement du modèle CNN
Problème: Le modèle confond certaines classes (ex: Toyota vs Nissan 240SX)
"""

import numpy as np
from collections import Counter
from pathlib import Path
import scipy.io
import sys

# Ajouter le chemin du projet
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import CARS_TRAIN_ANNOS_PATH, TRAIN_DIR, CARS_META_PATH

def analyze_class_distribution():
    """Analyser la distribution des classes dans le dataset"""
    print("📊 Analyse de la distribution des classes...\n")
    
    # Charger les annotations
    if not CARS_TRAIN_ANNOS_PATH.exists():
        print(f"❌ Fichier d'annotations introuvable: {CARS_TRAIN_ANNOS_PATH}")
        return
    
    annotations = scipy.io.loadmat(CARS_TRAIN_ANNOS_PATH)
    # Les annotations sont structurées différemment
    # Extraire les class IDs correctement
    class_ids = []
    for i in range(annotations['annotations'].shape[1]):
        class_id = annotations['annotations'][0, i]['class'][0, 0]
        class_ids.append(class_id)
    
    # Compter les occurrences de chaque classe
    class_counts = Counter(class_ids)
    
    # Charger les noms de classes
    if CARS_META_PATH.exists():
        meta = scipy.io.loadmat(CARS_META_PATH)
        class_names = [n[0] for n in meta['class_names'][0]]
    else:
        class_names = [f"Class {i}" for i in range(196)]
    
    # Trouver les classes problématiques
    nissan_idx = 170  # Nissan 240SX Coupe 1998
    toyota_camry_idx = 186  # Toyota Camry Sedan 2012
    
    print(f"🔍 Classes problématiques identifiées:")
    print(f"   - Nissan 240SX Coupe 1998 (index {nissan_idx}): {class_counts.get(nissan_idx-1, 0)} images")
    print(f"   - Toyota Camry Sedan 2012 (index {toyota_camry_idx}): {class_counts.get(toyota_camry_idx-1, 0)} images")
    
    # Statistiques générales
    counts_list = list(class_counts.values())
    print(f"\n📈 Statistiques générales:")
    print(f"   - Nombre total d'images: {sum(counts_list)}")
    print(f"   - Nombre de classes: {len(class_counts)}")
    print(f"   - Moyenne d'images par classe: {np.mean(counts_list):.1f}")
    print(f"   - Médiane d'images par classe: {np.median(counts_list):.1f}")
    print(f"   - Min d'images par classe: {min(counts_list)}")
    print(f"   - Max d'images par classe: {max(counts_list)}")
    
    # Classes avec peu d'images (potentiellement problématiques)
    min_threshold = np.median(counts_list) * 0.5
    under_represented = [(i+1, class_names[i], count) 
                        for i, count in enumerate(counts_list) 
                        if count < min_threshold]
    
    print(f"\n⚠️ Classes sous-représentées (< {min_threshold:.1f} images):")
    for class_id, name, count in sorted(under_represented, key=lambda x: x[2])[:10]:
        print(f"   - {name}: {count} images")
    
    return class_counts, class_names

def calculate_class_weights(class_counts):
    """Calculer les poids de classes pour équilibrer l'entraînement"""
    print("\n⚖️ Calcul des poids de classes...\n")
    
    total_samples = sum(class_counts.values())
    num_classes = len(class_counts)
    
    # Calculer les poids (inverse de la fréquence)
    class_weights = {}
    for class_id, count in class_counts.items():
        if count > 0:
            weight = total_samples / (num_classes * count)
            class_weights[int(class_id)] = weight
        else:
            class_weights[int(class_id)] = 1.0
    
    # Normaliser les poids (optionnel)
    max_weight = max(class_weights.values())
    class_weights = {k: v / max_weight * 2.0 for k, v in class_weights.items()}
    
    # Afficher les poids pour les classes problématiques
    nissan_idx = 170
    toyota_camry_idx = 186
    
    print(f"Poids pour les classes problématiques:")
    print(f"   - Nissan 240SX (index {nissan_idx}): {class_weights.get(nissan_idx-1, 1.0):.3f}")
    print(f"   - Toyota Camry (index {toyota_camry_idx}): {class_weights.get(toyota_camry_idx-1, 1.0):.3f}")
    
    return class_weights

def generate_training_recommendations():
    """Générer des recommandations pour améliorer l'entraînement"""
    print("\n💡 Recommandations pour améliorer l'entraînement:\n")
    
    recommendations = [
        "1. AUGMENTER LA PATIENCE DE EARLY STOPPING",
        "   - Actuel: patience=15",
        "   - Recommandé: patience=25 ou 30",
        "   - Le modèle s'arrête trop tôt (epoch 15), il a besoin de plus de temps",
        "",
        "2. UTILISER CLASS WEIGHTS",
        "   - Équilibrer les classes sous-représentées",
        "   - Donner plus de poids aux classes avec peu d'images",
        "   - Exemple: class_weight dans model.fit()",
        "",
        "3. AMÉLIORER LA DATA AUGMENTATION",
        "   - Rotation: 20° → 30°",
        "   - Zoom: 0.2 → 0.3",
        "   - Ajouter: brightness_range, channel_shift_range",
        "",
        "4. AUGMENTER LE NOMBRE D'EPOCHS",
        "   - Actuel: 50 epochs (arrêté à 15)",
        "   - Recommandé: 100 epochs avec patience=30",
        "",
        "5. RÉDUIRE LE LEARNING RATE INITIAL",
        "   - Actuel: 0.0001",
        "   - Recommandé: 0.00005 pour un apprentissage plus stable",
        "",
        "6. FOCAL LOSS (optionnel)",
        "   - Pour gérer les classes difficiles",
        "   - Donne plus d'importance aux exemples mal classés",
    ]
    
    for rec in recommendations:
        print(rec)

if __name__ == "__main__":
    print("=" * 70)
    print("🔧 DIAGNOSTIC DES PROBLÈMES D'ENTRAÎNEMENT CNN")
    print("=" * 70)
    print()
    
    # Analyser la distribution
    class_counts, class_names = analyze_class_distribution()
    
    # Calculer les poids
    if class_counts:
        class_weights = calculate_class_weights(class_counts)
    
    # Recommandations
    generate_training_recommendations()
    
    print("\n" + "=" * 70)
    print("✅ Diagnostic terminé")
    print("=" * 70)

