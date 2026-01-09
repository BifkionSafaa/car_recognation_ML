"""
Script pour corriger le notebook EfficientNet-B7 - Version 2
"""
import json
from pathlib import Path

notebook_path = Path("notebooks/10_train_efficientnet.ipynb")

print("="*60)
print("🔧 CORRECTION NOTEBOOK EFFICIENTNET-B7")
print("="*60)

# Lire le notebook
print(f"\n📖 Lecture du notebook: {notebook_path}")
with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"   ✅ Notebook chargé: {len(nb['cells'])} cellules")

modified = False
cell_found = None

# Parcourir les cellules
for cell_idx, cell in enumerate(nb['cells']):
    if cell.get('cell_type') != 'code':
        continue
    
    source_lines = cell.get('source', [])
    source_text = ''.join(source_lines)
    
    # Chercher la ligne avec class_weights_dict
    if 'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)' in source_text:
        print(f"\n✅ Cellule {cell_idx} trouvée avec class_weights_dict")
        cell_found = cell_idx
        
        # Modifier chaque ligne
        new_lines = []
        for i, line in enumerate(source_lines):
            if 'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)' in line:
                print(f"   📝 Modification de la ligne {i}")
                new_line = line.replace(
                    'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)',
                    'class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))  # ✅ CORRIGÉ: float() pour éviter erreur pickle'
                )
                new_lines.append(new_line)
                print(f"      Avant: {line.strip()[:70]}")
                print(f"      Après: {new_line.strip()[:70]}")
                modified = True
            else:
                new_lines.append(line)
        
        cell['source'] = new_lines

if modified:
    # Créer une sauvegarde
    backup_path = notebook_path.with_suffix('.ipynb.backup')
    print(f"\n💾 Création d'une sauvegarde: {backup_path}")
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    # Sauvegarder le notebook corrigé
    print(f"💾 Sauvegarde du notebook corrigé: {notebook_path}")
    with open(notebook_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    print("\n✅ Corrections appliquées avec succès!")
    print("="*60)
else:
    print("\n⚠️ Ligne non trouvée dans le notebook")
    print("   Vérifiez que le notebook contient bien cette ligne:")
    print("   class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)")
    print("="*60)









