"""
Script pour modifier le notebook EfficientNet avec les paramètres de fine-tuning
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
    
    source_lines = cell.get('source', [])
    if isinstance(source_lines, str):
        source_lines = source_lines.split('\n')
    
    modified = False
    new_source = []
    
    for line in source_lines:
        original_line = line
        
        # Modifier patience dans EarlyStopping
        if 'patience=30' in line and 'EarlyStopping' in ''.join(source_lines):
            line = line.replace('patience=30', 'patience=50  # ✅ AUGMENTÉ: Attendre 50 epochs (au lieu de 30)')
            if line != original_line:
                modified = True
                modifications.append(f"Cellule {i}: EarlyStopping patience 30 -> 50")
        
        # Modifier patience dans ReduceLROnPlateau
        if 'patience=15' in line and 'ReduceLROnPlateau' in ''.join(source_lines):
            line = line.replace('patience=15', 'patience=20  # ✅ AUGMENTÉ: Attendre 20 epochs (au lieu de 15)')
            if line != original_line:
                modified = True
                modifications.append(f"Cellule {i}: ReduceLROnPlateau patience 15 -> 20")
        
        # Ajouter initial_epoch dans model.fit
        if 'callbacks=callbacks' in line and 'model.fit' in ''.join(source_lines) and 'initial_epoch' not in ''.join(source_lines):
            new_source.append(line)
            # Ajouter initial_epoch après callbacks
            indent = len(line) - len(line.lstrip())
            new_source.append(' ' * indent + 'initial_epoch=initial_epoch,  # ✅ FINE-TUNING: Reprendre depuis epoch spécifié')
            modified = True
            modifications.append(f"Cellule {i}: initial_epoch ajouté dans model.fit")
            continue
        
        new_source.append(line)
    
    if modified:
        # Convertir en liste de strings si nécessaire
        cell['source'] = [l + '\n' if not l.endswith('\n') and i < len(new_source)-1 else l for i, l in enumerate(new_source)]

# Sauvegarder le notebook modifié
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

if modifications:
    print("✅ Modifications appliquées:")
    for mod in modifications:
        print(f"   - {mod}")
    print(f"\n✅ Notebook modifié avec succès: {notebook_path}")
else:
    print("ℹ️ Aucune modification nécessaire (peut-être déjà modifié)")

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
    
    source_lines = cell.get('source', [])
    if isinstance(source_lines, str):
        source_lines = source_lines.split('\n')
    
    modified = False
    new_source = []
    
    for line in source_lines:
        original_line = line
        
        # Modifier patience dans EarlyStopping
        if 'patience=30' in line and 'EarlyStopping' in ''.join(source_lines):
            line = line.replace('patience=30', 'patience=50  # ✅ AUGMENTÉ: Attendre 50 epochs (au lieu de 30)')
            if line != original_line:
                modified = True
                modifications.append(f"Cellule {i}: EarlyStopping patience 30 -> 50")
        
        # Modifier patience dans ReduceLROnPlateau
        if 'patience=15' in line and 'ReduceLROnPlateau' in ''.join(source_lines):
            line = line.replace('patience=15', 'patience=20  # ✅ AUGMENTÉ: Attendre 20 epochs (au lieu de 15)')
            if line != original_line:
                modified = True
                modifications.append(f"Cellule {i}: ReduceLROnPlateau patience 15 -> 20")
        
        # Ajouter initial_epoch dans model.fit
        if 'callbacks=callbacks' in line and 'model.fit' in ''.join(source_lines) and 'initial_epoch' not in ''.join(source_lines):
            new_source.append(line)
            # Ajouter initial_epoch après callbacks
            indent = len(line) - len(line.lstrip())
            new_source.append(' ' * indent + 'initial_epoch=initial_epoch,  # ✅ FINE-TUNING: Reprendre depuis epoch spécifié')
            modified = True
            modifications.append(f"Cellule {i}: initial_epoch ajouté dans model.fit")
            continue
        
        new_source.append(line)
    
    if modified:
        # Convertir en liste de strings si nécessaire
        cell['source'] = [l + '\n' if not l.endswith('\n') and i < len(new_source)-1 else l for i, l in enumerate(new_source)]

# Sauvegarder le notebook modifié
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

if modifications:
    print("✅ Modifications appliquées:")
    for mod in modifications:
        print(f"   - {mod}")
    print(f"\n✅ Notebook modifié avec succès: {notebook_path}")
else:
    print("ℹ️ Aucune modification nécessaire (peut-être déjà modifié)")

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
    
    source_lines = cell.get('source', [])
    if isinstance(source_lines, str):
        source_lines = source_lines.split('\n')
    
    modified = False
    new_source = []
    
    for line in source_lines:
        original_line = line
        
        # Modifier patience dans EarlyStopping
        if 'patience=30' in line and 'EarlyStopping' in ''.join(source_lines):
            line = line.replace('patience=30', 'patience=50  # ✅ AUGMENTÉ: Attendre 50 epochs (au lieu de 30)')
            if line != original_line:
                modified = True
                modifications.append(f"Cellule {i}: EarlyStopping patience 30 -> 50")
        
        # Modifier patience dans ReduceLROnPlateau
        if 'patience=15' in line and 'ReduceLROnPlateau' in ''.join(source_lines):
            line = line.replace('patience=15', 'patience=20  # ✅ AUGMENTÉ: Attendre 20 epochs (au lieu de 15)')
            if line != original_line:
                modified = True
                modifications.append(f"Cellule {i}: ReduceLROnPlateau patience 15 -> 20")
        
        # Ajouter initial_epoch dans model.fit
        if 'callbacks=callbacks' in line and 'model.fit' in ''.join(source_lines) and 'initial_epoch' not in ''.join(source_lines):
            new_source.append(line)
            # Ajouter initial_epoch après callbacks
            indent = len(line) - len(line.lstrip())
            new_source.append(' ' * indent + 'initial_epoch=initial_epoch,  # ✅ FINE-TUNING: Reprendre depuis epoch spécifié')
            modified = True
            modifications.append(f"Cellule {i}: initial_epoch ajouté dans model.fit")
            continue
        
        new_source.append(line)
    
    if modified:
        # Convertir en liste de strings si nécessaire
        cell['source'] = [l + '\n' if not l.endswith('\n') and i < len(new_source)-1 else l for i, l in enumerate(new_source)]

# Sauvegarder le notebook modifié
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

if modifications:
    print("✅ Modifications appliquées:")
    for mod in modifications:
        print(f"   - {mod}")
    print(f"\n✅ Notebook modifié avec succès: {notebook_path}")
else:
    print("ℹ️ Aucune modification nécessaire (peut-être déjà modifié)")
