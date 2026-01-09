"""Analyse simple de l'équilibrage"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import scipy.io
    import numpy as np
    from collections import Counter
    from src.config import CARS_TRAIN_ANNOS_PATH, CARS_META_PATH
    
    print("Chargement...")
    
    mat = scipy.io.loadmat(str(CARS_TRAIN_ANNOS_PATH))
    annotations = mat['annotations'][0]
    
    class_ids = []
    for ann in annotations:
        if 'class' in ann.dtype.names:
            class_id = ann['class'][0, 0] - 1
            class_ids.append(class_id)
    
    class_counts = Counter(class_ids)
    counts = list(class_counts.values())
    
    print(f"Total images: {len(class_ids)}")
    print(f"Classes: {len(class_counts)}")
    print(f"Min: {min(counts)}, Max: {max(counts)}, Moyenne: {np.mean(counts):.1f}")
    print(f"Ratio max/min: {max(counts)/min(counts):.2f}x")
    
except Exception as e:
    print(f"ERREUR: {e}")
    import traceback
    traceback.print_exc()










