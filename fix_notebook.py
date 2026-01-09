"""
Script pour corriger le notebook EfficientNet-B7
"""
import json
from pathlib import Path

notebook_path = Path("notebooks/10_train_efficientnet.ipynb")

print(f"📖 Lecture du notebook: {notebook_path}")

# Lire le notebook
with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

modified = False

# Parcourir les cellules
for cell in nb['cells']:
    if cell.get('cell_type') != 'code':
        continue
    
    source_lines = cell.get('source', [])
    
    # CORRECTION 1: Convertir class_weights_dict en float Python natif
    for i, line in enumerate(source_lines):
        if 'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)' in line:
            print(f"✅ Correction trouvée: ligne avec class_weights_dict")
            # Remplacer la ligne
            source_lines[i] = line.replace(
                'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)',
                'class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))  # ✅ CORRIGÉ: float() pour éviter erreur pickle'
            )
            cell['source'] = source_lines
            modified = True
            print(f"   ✅ Ligne modifiée: {source_lines[i][:80]}...")

if modified:
    # Créer une sauvegarde
    backup_path = notebook_path.with_suffix('.ipynb.backup')
    print(f"💾 Création d'une sauvegarde: {backup_path}")
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    # Sauvegarder le notebook corrigé
    print(f"💾 Sauvegarde du notebook corrigé: {notebook_path}")
    with open(notebook_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    print("✅ Corrections appliquées avec succès!")
else:
    print("⚠️ Aucune modification nécessaire ou ligne non trouvée")









