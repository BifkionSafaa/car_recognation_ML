"""
Script pour essayer de récupérer les poids depuis le fichier corrompu
"""
import tensorflow as tf
from pathlib import Path

model_path = Path("models/car_cnn_efficientnet.h5")

print("="*60)
print("🔧 TENTATIVE DE RÉCUPÉRATION DES POIDS")
print("="*60)

if not model_path.exists():
    print(f"❌ Fichier introuvable: {model_path}")
    exit(1)

print(f"📁 Fichier trouvé: {model_path}")
print(f"   Taille: {model_path.stat().st_size} bytes")

# Essayer de charger seulement les weights
try:
    print("\n1️⃣ Tentative 1: Charger le modèle complet...")
    model = tf.keras.models.load_model(str(model_path))
    print("✅ Modèle chargé avec succès!")
    print(f"   Architecture: {model.summary()}")
except Exception as e:
    print(f"❌ Échec: {e}")
    
    # Essayer de charger seulement les weights
    try:
        print("\n2️⃣ Tentative 2: Charger seulement les weights...")
        import h5py
        with h5py.File(str(model_path), 'r') as f:
            print("✅ Fichier H5 peut être ouvert")
            print(f"   Clés disponibles: {list(f.keys())}")
            
            # Chercher les weights
            if 'model_weights' in f:
                print("✅ 'model_weights' trouvé!")
                weights_group = f['model_weights']
                print(f"   Sous-groupes: {list(weights_group.keys())}")
            else:
                print("❌ 'model_weights' non trouvé")
                
    except Exception as e2:
        print(f"❌ Échec: {e2}")
        
        # Dernière tentative: vérifier si c'est juste un problème de config
        try:
            print("\n3️⃣ Tentative 3: Charger avec compile=False...")
            model = tf.keras.models.load_model(str(model_path), compile=False)
            print("✅ Modèle chargé (sans compilation)!")
            print("   Vous pouvez maintenant recompiler et continuer l'entraînement")
        except Exception as e3:
            print(f"❌ Échec final: {e3}")
            print("\n💡 Le fichier est vraiment corrompu. Il faut repartir depuis le début.")

print("\n" + "="*60)









