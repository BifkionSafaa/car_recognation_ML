"""
Script pour modifier les callbacks dans le notebook EfficientNet
"""
import json
from pathlib import Path

notebook_path = Path("notebooks/10_train_efficientnet.ipynb")

# Charger le notebook
with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

modifications = []

# Modifier les cellules
for i, cell in enumerate(nb['cells']):
    if cell.get('cell_type') != 'code':
        continue
    
    source = cell.get('source', [])
    if not source:
        continue
    
    # Convertir en liste si c'est une string
    if isinstance(source, str):
        source = source.split('\n')
        source = [s + '\n' if not s.endswith('\n') else s for s in source]
    
    new_source = []
    cell_modified = False
    
    for line in source:
        original = line
        
        # Modifier patience=30 dans EarlyStopping
        if 'patience=30' in line and 'EarlyStopping' in ''.join(source):
            line = line.replace('patience=30', 'patience=50  # ✅ AUGMENTÉ: Attendre 50 epochs (au lieu de 30)')
            if line != original:
                cell_modified = True
                modifications.append(f"Cellule {i}: EarlyStopping patience 30->50")
        
        # Modifier patience=15 dans ReduceLROnPlateau
        if 'patience=15' in line and 'ReduceLROnPlateau' in ''.join(source):
            line = line.replace('patience=15', 'patience=20  # ✅ AUGMENTÉ: Attendre 20 epochs (au lieu de 15)')
            if line != original:
                cell_modified = True
                modifications.append(f"Cellule {i}: ReduceLROnPlateau patience 15->20")
        
        # Modifier les messages d'affichage
        if 'patience=30' in line and 'Early Stopping' in ''.join(source):
            line = line.replace('patience=30', 'patience=50 (augmenté pour fine-tuning)')
            if line != original:
                cell_modified = True
        
        if 'patience=15' in line and 'Reduce LR' in ''.join(source):
            line = line.replace('patience=15', 'patience=20 (augmenté)')
            if line != original:
                cell_modified = True
        
        new_source.append(line)
    
    if cell_modified:
        cell['source'] = new_source

# Sauvegarder
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

if modifications:
    print("✅ Modifications appliquées:")
    for mod in modifications:
        print(f"   - {mod}")
else:
    print("ℹ️ Vérification des modifications...")

print(f"\n✅ Notebook sauvegardé: {notebook_path}")



