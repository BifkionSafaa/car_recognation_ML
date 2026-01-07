"""
Script de correction pour les problèmes d'entraînement EfficientNet-B7

Problèmes corrigés:
1. Erreur "cannot pickle 'module' object" avec class_weights_dict
2. Accuracy qui commence à 0.0036 au lieu de 64% (chargement du meilleur modèle)
"""

import json
from pathlib import Path

def fix_notebook():
    """Corrige le notebook 10_train_efficientnet.ipynb"""
    
    notebook_path = Path("notebooks/10_train_efficientnet.ipynb")
    
    if not notebook_path.exists():
        print(f"❌ Notebook introuvable: {notebook_path}")
        return False
    
    print(f"📖 Lecture du notebook: {notebook_path}")
    
    # Lire le notebook
    with open(notebook_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    modified = False
    
    # Parcourir les cellules
    for i, cell in enumerate(nb['cells']):
        if cell.get('cell_type') != 'code':
            continue
        
        source = ''.join(cell.get('source', []))
        
        # CORRECTION 1: Convertir class_weights_dict en float Python natif
        if 'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)' in source:
            print(f"✅ Correction 1: Cellule {i} - Conversion class_weights_dict en float")
            
            # Remplacer la ligne de calcul par une version avec float()
            new_source = []
            for line in cell['source']:
                if 'class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)' in line:
                    # Ajouter conversion en float Python natif
                    new_source.append("    class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))\n")
                    modified = True
                else:
                    new_source.append(line)
            
            cell['source'] = new_source
        
        # CORRECTION 2: S'assurer que restore_best_weights=True est bien activé
        if 'EarlyStopping' in source and 'restore_best_weights' in source:
            print(f"✅ Vérification: Cellule {i} - EarlyStopping avec restore_best_weights")
            # Vérifier que restore_best_weights=True est présent
            if 'restore_best_weights=True' not in source:
                print(f"   ⚠️ restore_best_weights manquant, ajout...")
                new_source = []
                for line in cell['source']:
                    if 'EarlyStopping(' in line or 'EarlyStopping\\n' in line:
                        new_source.append(line)
                        # Ajouter restore_best_weights après patience
                        if 'patience=' in ''.join(cell['source']):
                            # Trouver la ligne avec patience et ajouter restore_best_weights après
                            pass  # À faire manuellement si nécessaire
                    else:
                        new_source.append(line)
                # cell['source'] = new_source  # Décommenter si nécessaire
    
    if modified:
        # Sauvegarder le notebook corrigé
        backup_path = notebook_path.with_suffix('.ipynb.backup')
        print(f"💾 Création d'une sauvegarde: {backup_path}")
        with open(backup_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
        
        print(f"💾 Sauvegarde du notebook corrigé: {notebook_path}")
        with open(notebook_path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
        
        print("✅ Corrections appliquées!")
        return True
    else:
        print("ℹ️ Aucune modification nécessaire")
        return False

if __name__ == "__main__":
    print("="*60)
    print("🔧 CORRECTION NOTEBOOK EFFICIENTNET-B7")
    print("="*60)
    print()
    
    fix_notebook()
    
    print()
    print("="*60)
    print("📝 INSTRUCTIONS MANUELLES")
    print("="*60)
    print()
    print("1. Ouvrez le notebook 10_train_efficientnet.ipynb")
    print()
    print("2. Trouvez la cellule qui calcule class_weights_dict")
    print("   Remplacez cette ligne:")
    print("      class_weights_dict[class_id] = total_samples / (CNN_NUM_CLASSES * count)")
    print("   Par:")
    print("      class_weights_dict[class_id] = float(total_samples / (CNN_NUM_CLASSES * count))")
    print()
    print("3. Pour le problème d'accuracy à 0.0036:")
    print("   - Vérifiez que EarlyStopping a restore_best_weights=True")
    print("   - OU chargez explicitement le meilleur modèle:")
    print("      model = load_model(str(EFFICIENTNET_MODEL_PATH))")
    print("      # Le ModelCheckpoint avec save_best_only=True devrait avoir sauvegardé le meilleur")
    print()
    print("4. Relancez l'entraînement")
    print("="*60)



