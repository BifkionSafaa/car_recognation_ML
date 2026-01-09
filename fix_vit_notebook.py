import json

# Lire le notebook
with open('notebooks/11_train_vit.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Trouver la cellule avec les imports
for cell in nb['cells']:
    if cell.get('cell_type') == 'code':
        source = ''.join(cell.get('source', []))
        if 'Vision Transformer - Installation si nécessaire' in source:
            # Remplacer le code
            new_code = """# Vision Transformer - Installation si nécessaire
import subprocess

# Étape 1: Vérifier et installer tensorflow_addons d'abord (dépendance requise)
try:
    import tensorflow_addons as tfa
    print("✅ tensorflow_addons déjà installé")
except ImportError:
    print("⚠️ tensorflow_addons non installé. Installation...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow-addons"], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import tensorflow_addons as tfa
    print("✅ tensorflow_addons installé")

# Étape 2: Maintenant installer et importer vit_keras
try:
    from vit_keras import vit, utils
    VIT_AVAILABLE = True
    print("✅ vit-keras disponible")
except ImportError:
    print("⚠️ vit-keras non installé. Installation...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "vit-keras"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from vit_keras import vit, utils
    VIT_AVAILABLE = True
    print("✅ vit-keras installé et importé")
"""
            cell['source'] = new_code.split('\n')
            break

# Sauvegarder
with open('notebooks/11_train_vit.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print("✅ Notebook corrigé!")









