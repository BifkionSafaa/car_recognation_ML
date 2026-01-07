"""
Script pour créer un dataset parfaitement équilibré
Chaque classe aura exactement le même nombre d'images (0.51% chacune)
"""
import sys
from pathlib import Path
import scipy.io
import numpy as np
from collections import Counter
import random
import shutil
from PIL import Image
import cv2

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import (
    CARS_TRAIN_ANNOS_PATH,
    CARS_META_PATH,
    TRAIN_DIR,
    DATASET_CARS_DIR
)

print("="*100)
print("CRÉATION D'UN DATASET PARFAITEMENT ÉQUILIBRÉ")
print("="*100)

# Configuration
TARGET_COUNT = 'median'  # 'median', 'mean', 'min', ou un nombre fixe
OUTPUT_DIR = DATASET_CARS_DIR / "cars_train_balanced" / "cars_train_balanced"
BACKUP_ORIGINAL = True  # Créer une copie de sauvegarde avant modification

print(f"\n📁 Dossier de sortie: {OUTPUT_DIR}")
print(f"⚠️  Le dataset original sera préservé (nouveau dossier créé)")

# Charger les métadonnées
print("\n📂 Chargement des métadonnées...")
meta = scipy.io.loadmat(CARS_META_PATH)
class_names = [name[0] for name in meta['class_names'][0]]
ideal_pct = 100.0 / len(class_names)
print(f"✅ {len(class_names)} classes")
print(f"✅ Pourcentage idéal par classe: {ideal_pct:.2f}%")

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
                'image_path': image_path,
                'bbox': {
                    'x1': ann['bbox_x1'][0, 0],
                    'y1': ann['bbox_y1'][0, 0],
                    'x2': ann['bbox_x2'][0, 0],
                    'y2': ann['bbox_y2'][0, 0]
                }
            })

total_images = sum(len(images) for images in data_by_class.values())
print(f"✅ {total_images} images chargées")
print(f"✅ {len(data_by_class)} classes trouvées")

# Calculer le nombre cible d'images par classe
class_counts = {class_id: len(images) for class_id, images in data_by_class.items()}
counts = list(class_counts.values())

if TARGET_COUNT == 'median':
    target_count = int(np.median(counts))
elif TARGET_COUNT == 'mean':
    target_count = int(np.mean(counts))
elif TARGET_COUNT == 'min':
    target_count = min(counts)
else:
    target_count = int(TARGET_COUNT)

print(f"\n📊 Distribution actuelle:")
print(f"   Minimum: {min(counts)} images/classe")
print(f"   Maximum: {max(counts)} images/classe")
print(f"   Moyenne: {np.mean(counts):.1f} images/classe")
print(f"   Médiane: {np.median(counts):.1f} images/classe")
print(f"\n🎯 Nombre cible par classe: {target_count} images")
print(f"   (Pourcentage: {target_count/total_images*100:.2f}% par classe)")

# Demander confirmation
print("\n" + "="*100)
print("⚠️  CONFIRMATION REQUISE")
print("="*100)
print(f"\nCette opération va:")
print(f"  - Créer un nouveau dataset dans: {OUTPUT_DIR}")
print(f"  - Chaque classe aura exactement {target_count} images")
print(f"  - Images à supprimer: {sum(max(0, len(imgs) - target_count) for imgs in data_by_class.values())}")
print(f"  - Images à dupliquer: {sum(max(0, target_count - len(imgs)) for imgs in data_by_class.values())}")
print(f"\nLe dataset original sera préservé (non modifié)")

response = input("\nContinuer ? (oui/non): ").strip().lower()
if response not in ['oui', 'o', 'yes', 'y']:
    print("❌ Opération annulée")
    sys.exit(0)

# Créer le dossier de sortie
print("\n📁 Création du dossier de sortie...")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print(f"✅ Dossier créé: {OUTPUT_DIR}")

# Fonction pour appliquer des transformations simples (pour les duplications)
def apply_simple_augmentation(image_path, output_path, aug_type='none'):
    """Applique une transformation simple à une image"""
    img = cv2.imread(str(image_path))
    if img is None:
        return False
    
    if aug_type == 'none':
        result = img
    elif aug_type == 'flip_h':
        result = cv2.flip(img, 1)  # Flip horizontal
    elif aug_type == 'flip_v':
        result = cv2.flip(img, 0)  # Flip vertical
    elif aug_type == 'bright':
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.1, 0, 255)
        result = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    elif aug_type == 'dark':
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 0.9, 0, 255)
        result = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    else:
        result = img
    
    cv2.imwrite(str(output_path), result)
    return True

# Équilibrer chaque classe
print("\n" + "="*100)
print("ÉQUILIBRAGE DES CLASSES")
print("="*100)

balanced_data = {}
new_annotations = []
total_removed = 0
total_added = 0
augmentations = ['none', 'flip_h', 'flip_v', 'bright', 'dark']

for class_id in sorted(data_by_class.keys()):
    images = data_by_class[class_id]
    current_count = len(images)
    
    if current_count > target_count:
        # UNDERSAMPLING : Sélectionner aléatoirement target_count images
        random.seed(42 + int(class_id))  # Seed différent par classe pour reproductibilité
        selected = random.sample(images, target_count)
        balanced_data[class_id] = selected
        total_removed += current_count - target_count
        print(f"Classe {class_id:3d} ({class_names[class_id][:40]:<40}): {current_count:3d} → {target_count:3d} (supprimé {current_count - target_count})")
        
    elif current_count < target_count:
        # OVERSAMPLING : Dupliquer avec transformations
        needed = target_count - current_count
        duplicates = []
        
        # Dupliquer avec différentes transformations
        random.seed(42 + int(class_id))  # Seed pour reproductibilité
        for i in range(needed):
            source_idx = i % current_count
            source_img = images[source_idx]
            aug_type = augmentations[i % len(augmentations)]
            
            # Nouveau nom de fichier
            base_name = source_img['filename'].replace('.jpg', '')
            new_filename = f"{base_name}_aug{i+1}.jpg"
            
            duplicates.append({
                'filename': new_filename,
                'class_id': class_id,
                'image_path': OUTPUT_DIR / new_filename,
                'bbox': source_img['bbox'],
                'source_path': source_img['image_path'],
                'aug_type': aug_type
            })
        
        balanced_data[class_id] = images + duplicates
        total_added += needed
        print(f"Classe {class_id:3d} ({class_names[class_id][:40]:<40}): {current_count:3d} → {target_count:3d} (ajouté {needed})")
        
    else:
        # Déjà équilibré
        balanced_data[class_id] = images
        print(f"Classe {class_id:3d} ({class_names[class_id][:40]:<40}): {current_count:3d} → {target_count:3d} (déjà équilibré)")

print(f"\n📊 Résumé:")
print(f"   Images supprimées: {total_removed}")
print(f"   Images ajoutées (dupliquées): {total_added}")
print(f"   Total final: {sum(len(imgs) for imgs in balanced_data.values())} images")
print(f"   Images par classe: {target_count} (exactement)")

# Copier/créer les images
print("\n" + "="*100)
print("COPIE/CRÉATION DES IMAGES")
print("="*100)

image_counter = 0
for class_id in sorted(balanced_data.keys()):
    for img_data in balanced_data[class_id]:
        output_path = OUTPUT_DIR / img_data['filename']
        
        if 'source_path' in img_data:
            # Image dupliquée avec augmentation
            apply_simple_augmentation(img_data['source_path'], output_path, img_data['aug_type'])
        else:
            # Image originale : copier
            shutil.copy2(img_data['image_path'], output_path)
        
        image_counter += 1
        if image_counter % 100 == 0:
            print(f"   {image_counter} images traitées...")
        
        # Créer l'annotation
        new_ann = {
            'fname': img_data['filename'],
            'class': class_id + 1,  # +1 car classes commencent à 1 dans .mat
            'bbox_x1': img_data['bbox']['x1'],
            'bbox_y1': img_data['bbox']['y1'],
            'bbox_x2': img_data['bbox']['x2'],
            'bbox_y2': img_data['bbox']['y2']
        }
        new_annotations.append(new_ann)

print(f"✅ {image_counter} images copiées/créées")

# Créer le nouveau fichier d'annotations
print("\n" + "="*100)
print("CRÉATION DU FICHIER D'ANNOTATIONS")
print("="*100)

# Convertir en format MATLAB
annotations_array = np.array([(
    new_ann['fname'],
    new_ann['class'],
    new_ann['bbox_x1'],
    new_ann['bbox_y1'],
    new_ann['bbox_x2'],
    new_ann['bbox_y2']
) for new_ann in new_annotations], dtype=[
    ('fname', 'O'),
    ('class', 'i4'),
    ('bbox_x1', 'i4'),
    ('bbox_y1', 'i4'),
    ('bbox_x2', 'i4'),
    ('bbox_y2', 'i4')
])

# Créer la structure MATLAB
annotations_struct = np.zeros((len(new_annotations),), dtype=annotations_array.dtype)
for i, ann in enumerate(new_annotations):
    annotations_struct[i]['fname'] = ann['fname']
    annotations_struct[i]['class'] = ann['class']
    annotations_struct[i]['bbox_x1'] = ann['bbox_x1']
    annotations_struct[i]['bbox_y1'] = ann['bbox_y1']
    annotations_struct[i]['bbox_x2'] = ann['bbox_x2']
    annotations_struct[i]['bbox_y2'] = ann['bbox_y2']

# Sauvegarder
devkit_dir = DATASET_CARS_DIR / "car_devkit_balanced" / "devkit"
devkit_dir.mkdir(parents=True, exist_ok=True)

new_annos_path = devkit_dir / "cars_train_annos.mat"
scipy.io.savemat(str(new_annos_path), {
    'annotations': annotations_struct
}, format='5')

# Copier aussi les métadonnées
shutil.copy2(CARS_META_PATH, devkit_dir / "cars_meta.mat")

print(f"✅ Annotations sauvegardées: {new_annos_path}")
print(f"✅ Métadonnées copiées: {devkit_dir / 'cars_meta.mat'}")

# Vérification finale
print("\n" + "="*100)
print("VÉRIFICATION FINALE")
print("="*100)

final_counts = Counter([img['class_id'] for class_imgs in balanced_data.values() for img in class_imgs])
final_counts_list = list(final_counts.values())

print(f"✅ Total images: {sum(final_counts_list)}")
print(f"✅ Classes: {len(final_counts_list)}")
print(f"✅ Images par classe: {target_count} (toutes identiques)")
print(f"✅ Minimum: {min(final_counts_list)}")
print(f"✅ Maximum: {max(final_counts_list)}")
print(f"✅ Ratio: {max(final_counts_list)/min(final_counts_list):.2f}x (parfaitement équilibré!)")

# Créer un fichier de rapport
report_file = DATASET_CARS_DIR / "balance_report.txt"
with open(report_file, 'w', encoding='utf-8') as f:
    f.write("="*100 + "\n")
    f.write("RAPPORT D'ÉQUILIBRAGE DU DATASET\n")
    f.write("="*100 + "\n\n")
    f.write(f"Date: {Path(__file__).stat().st_mtime}\n\n")
    f.write(f"Nombre cible par classe: {target_count} images\n")
    f.write(f"Total images final: {sum(final_counts_list)}\n")
    f.write(f"Images supprimées: {total_removed}\n")
    f.write(f"Images ajoutées: {total_added}\n\n")
    f.write(f"Dossier dataset: {OUTPUT_DIR}\n")
    f.write(f"Dossier annotations: {devkit_dir}\n")

print(f"\n💾 Rapport sauvegardé: {report_file}")

print("\n" + "="*100)
print("✅ DATASET ÉQUILIBRÉ CRÉÉ AVEC SUCCÈS!")
print("="*100)
print(f"\n📁 Nouveau dataset: {OUTPUT_DIR}")
print(f"📁 Nouvelles annotations: {new_annos_path}")
print(f"\n💡 Pour utiliser ce dataset, mettez à jour src/config.py:")
print(f"   TRAIN_DIR = Path('{OUTPUT_DIR.relative_to(project_root)}')")
print(f"   CARS_TRAIN_ANNOS_PATH = Path('{new_annos_path.relative_to(project_root)}')")

