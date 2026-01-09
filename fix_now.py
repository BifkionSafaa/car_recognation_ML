import json

# Lire le notebook
with open('notebooks/10_train_efficientnet.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"Notebook chargé: {len(nb['cells'])} cellules")

# Trouver et modifier la ligne
found = False
for cell_idx, cell in enumerate(nb['cells']):
    if cell.get('cell_type') == 'code':
        source = cell.get('source', [])
        for i, line in enumerate(source):
            # Chercher avec différentes variations
            if 'class_weights_dict[class_id]' in line and 'total_samples' in line and 'CNN_NUM_CLASSES' in line:
                print(f"✅ Cellule {cell_idx}, ligne {i} trouvée!")
                print(f"   Avant: {repr(line[:100])}")
                
                # Remplacer
                if 'float(' not in line:  # Ne pas modifier si déjà corrigé
                    new_line = line.replace(
                        'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)',
                        'class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))  # CORRIGE'
                    )
                    source[i] = new_line
                    cell['source'] = source
                    found = True
                    print(f"   Après: {repr(new_line[:100])}")
                else:
                    print("   Déjà corrigé!")
                break

if found:
    # Sauvegarder
    with open('notebooks/10_train_efficientnet.ipynb', 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("✅ Modification appliquée et sauvegardée!")
else:
    print("⚠️ Ligne non trouvée. Recherche de variations...")
    # Chercher toutes les lignes avec class_weights_dict
    for cell_idx, cell in enumerate(nb['cells']):
        if cell.get('cell_type') == 'code':
            source = cell.get('source', [])
            for i, line in enumerate(source):
                if 'class_weights_dict' in line:
                    print(f"   Cellule {cell_idx}, ligne {i}: {repr(line[:100])}")


# Lire le notebook
with open('notebooks/10_train_efficientnet.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"Notebook chargé: {len(nb['cells'])} cellules")

# Trouver et modifier la ligne
found = False
for cell_idx, cell in enumerate(nb['cells']):
    if cell.get('cell_type') == 'code':
        source = cell.get('source', [])
        for i, line in enumerate(source):
            # Chercher avec différentes variations
            if 'class_weights_dict[class_id]' in line and 'total_samples' in line and 'CNN_NUM_CLASSES' in line:
                print(f"✅ Cellule {cell_idx}, ligne {i} trouvée!")
                print(f"   Avant: {repr(line[:100])}")
                
                # Remplacer
                if 'float(' not in line:  # Ne pas modifier si déjà corrigé
                    new_line = line.replace(
                        'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)',
                        'class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))  # CORRIGE'
                    )
                    source[i] = new_line
                    cell['source'] = source
                    found = True
                    print(f"   Après: {repr(new_line[:100])}")
                else:
                    print("   Déjà corrigé!")
                break

if found:
    # Sauvegarder
    with open('notebooks/10_train_efficientnet.ipynb', 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("✅ Modification appliquée et sauvegardée!")
else:
    print("⚠️ Ligne non trouvée. Recherche de variations...")
    # Chercher toutes les lignes avec class_weights_dict
    for cell_idx, cell in enumerate(nb['cells']):
        if cell.get('cell_type') == 'code':
            source = cell.get('source', [])
            for i, line in enumerate(source):
                if 'class_weights_dict' in line:
                    print(f"   Cellule {cell_idx}, ligne {i}: {repr(line[:100])}")


# Lire le notebook
with open('notebooks/10_train_efficientnet.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"Notebook chargé: {len(nb['cells'])} cellules")

# Trouver et modifier la ligne
found = False
for cell_idx, cell in enumerate(nb['cells']):
    if cell.get('cell_type') == 'code':
        source = cell.get('source', [])
        for i, line in enumerate(source):
            # Chercher avec différentes variations
            if 'class_weights_dict[class_id]' in line and 'total_samples' in line and 'CNN_NUM_CLASSES' in line:
                print(f"✅ Cellule {cell_idx}, ligne {i} trouvée!")
                print(f"   Avant: {repr(line[:100])}")
                
                # Remplacer
                if 'float(' not in line:  # Ne pas modifier si déjà corrigé
                    new_line = line.replace(
                        'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)',
                        'class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))  # CORRIGE'
                    )
                    source[i] = new_line
                    cell['source'] = source
                    found = True
                    print(f"   Après: {repr(new_line[:100])}")
                else:
                    print("   Déjà corrigé!")
                break

if found:
    # Sauvegarder
    with open('notebooks/10_train_efficientnet.ipynb', 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("✅ Modification appliquée et sauvegardée!")
else:
    print("⚠️ Ligne non trouvée. Recherche de variations...")
    # Chercher toutes les lignes avec class_weights_dict
    for cell_idx, cell in enumerate(nb['cells']):
        if cell.get('cell_type') == 'code':
            source = cell.get('source', [])
            for i, line in enumerate(source):
                if 'class_weights_dict' in line:
                    print(f"   Cellule {cell_idx}, ligne {i}: {repr(line[:100])}")

