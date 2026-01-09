# 🔧 Guide de Fine-tuning EfficientNet-B7

## 📋 Objectif

Améliorer la précision d'EfficientNet-B7 de **64.46%** à **70%+** en reprenant l'entraînement depuis le meilleur modèle (epoch 120) avec des paramètres optimisés.

## ⚙️ Paramètres Optimisés

### Changements par rapport à l'entraînement initial :

| Paramètre | Avant | Après | Raison |
|-----------|-------|-------|--------|
| **Learning Rate** | 1.875e-07 | 3e-07 | Augmenté pour apprendre plus vite |
| **Early Stopping Patience** | 30 | 50 | Plus de patience pour permettre plus d'apprentissage |
| **Reduce LR Patience** | 15 | 20 | Plus de temps avant de réduire le LR |
| **Couches dégelées** | ~100 | 200 | Fine-tuning plus profond |
| **Epochs cibles** | 300 | 500 | Plus d'epochs pour atteindre 70%+ |

## 🚀 Utilisation

### Option 1 : Script Python (Recommandé)

```bash
python scripts/finetune_efficientnet.py
```

### Option 2 : Notebook Jupyter

1. Ouvrir `notebooks/10_train_efficientnet.ipynb`
2. Modifier les paramètres dans la section "Fine-tuning"
3. Exécuter les cellules

## 📊 Résultats Attendus

### Avant Fine-tuning :
- **Val Accuracy** : 64.46% (epoch 120)
- **Top-5 Accuracy** : 80.11%
- **Epochs** : 146/400 (arrêté tôt)

### Après Fine-tuning (Objectif) :
- **Val Accuracy** : 70%+ 
- **Top-5 Accuracy** : 85%+
- **Epochs** : 200-300 (selon early stopping)

## ⚠️ Prérequis

1. **Modèle entraîné** : `models/car_cnn_efficientnet.h5` doit exister
2. **Dataset** : Stanford Cars dataset dans `data/dataset_cars/`
3. **Mémoire** : Au moins 16GB RAM recommandé
4. **Temps** : Plusieurs heures selon votre matériel

## 🔍 Vérification

Avant de lancer le fine-tuning, vérifiez :

```python
from pathlib import Path
model_path = Path("models/car_cnn_efficientnet.h5")
if model_path.exists():
    print(f"✅ Modèle trouvé: {model_path}")
    print(f"   Taille: {model_path.stat().st_size / (1024*1024):.1f} MB")
else:
    print("❌ Modèle introuvable. Entraînez d'abord EfficientNet-B7.")
```

## 📈 Monitoring

Pendant l'entraînement, surveillez :

1. **Val Accuracy** : Doit augmenter progressivement
2. **Val Loss** : Doit diminuer
3. **Learning Rate** : Sera réduit automatiquement si plateau
4. **Early Stopping** : S'arrêtera si pas d'amélioration pendant 50 epochs

## 🎯 Ajustements Possibles

Si la précision n'améliore pas, essayez :

1. **Augmenter le Learning Rate** : `3e-07` → `5e-07`
2. **Dégeler plus de couches** : `200` → `300`
3. **Augmenter la patience** : `50` → `60`
4. **Réduire le batch size** : `8` → `4` (si problème de mémoire)

## 💡 Conseils

- **Ne pas interrompre** : Laissez l'entraînement se terminer naturellement
- **Sauvegarde automatique** : Le meilleur modèle est sauvegardé automatiquement
- **Reprendre** : Vous pouvez relancer le script pour continuer l'entraînement
- **Patience** : Le fine-tuning peut prendre 6-12 heures sur CPU

## 📝 Notes

- Le script reprend depuis l'epoch 120 (meilleur modèle précédent)
- Les poids du meilleur modèle sont restaurés automatiquement
- Le modèle est sauvegardé à chaque amélioration de val_accuracy









