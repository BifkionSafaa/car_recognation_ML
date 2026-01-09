# 📊 Guide de Benchmark - Comparaison des Modèles

## 🎯 Objectif

Ce guide explique comment utiliser le script de benchmark pour comparer les performances de **ResNet50** et **EfficientNet-B7**.

## ⚠️ Prérequis

### 1. Modèles entraînés

Les deux modèles doivent être entraînés et sauvegardés :

- **ResNet50** : `models/car_cnn.h5`
- **EfficientNet-B7** : `models/car_cnn_efficientnet.h5`

### 2. Dataset de test

Le dataset Stanford Cars doit être présent dans `data/dataset_cars/`.

### 3. Dépendances

```bash
pip install tensorflow scipy pillow numpy
```

## 🚀 Utilisation

### Exécuter le benchmark

```bash
python scripts/benchmark_models.py
```

### Ce que fait le script

1. **Vérifie la présence des modèles**
   - Si EfficientNet-B7 n'est pas encore entraîné, le script l'indiquera et continuera avec ResNet50 uniquement

2. **Charge les données de test**
   - Utilise 100 images de test du dataset Stanford Cars

3. **Benchmark chaque modèle**
   - Mesure la latence (temps de traitement)
   - Calcule le débit (images par seconde)
   - Évalue la précision (si les annotations sont disponibles)
   - Mesure la taille du modèle

4. **Compare les modèles**
   - Identifie le modèle le plus rapide
   - Identifie le modèle le plus précis
   - Calcule le facteur d'accélération

5. **Sauvegarde les résultats**
   - Génère `models/benchmark_results.json` avec tous les résultats

## 📊 Métriques mesurées

### Latence
- **Moyenne** : Temps moyen de traitement par image
- **Médiane** : Temps médian
- **Min/Max** : Temps minimum et maximum
- **P95/P99** : Percentiles 95 et 99

### Débit (Throughput)
- **Images par seconde** : Nombre d'images traitées par seconde

### Précision
- **Top-1 Accuracy** : Pourcentage de prédictions correctes

### Taille
- **Taille du modèle** : En MB

## 📁 Résultats

Les résultats sont sauvegardés dans `models/benchmark_results.json` :

```json
{
  "timestamp": "2024-01-15 10:30:00",
  "results": [
    {
      "model_name": "ResNet50",
      "latency": {
        "mean": 0.523,
        "median": 0.512,
        ...
      },
      "throughput": {
        "images_per_second": 1.91
      },
      "accuracy": 64.52,
      ...
    },
    {
      "model_name": "EfficientNet-B7",
      ...
    }
  ],
  "comparison": {
    "fastest": "ResNet50",
    "most_accurate": "EfficientNet-B7",
    ...
  }
}
```

## 💡 Interprétation des résultats

### Exemple de résultats attendus

```
🏆 Fastest Model: ResNet50
   Latency: 0.523s
   Speedup: 3.8x

🎯 Most Accurate: EfficientNet-B7
   Accuracy: 75.2%

💾 Model Sizes:
   ResNet50: 172.80 MB
   EfficientNet-B7: 245.60 MB
```

### Recommandations

- **Pour la vitesse** : Utilisez ResNet50
- **Pour la précision** : Utilisez EfficientNet-B7
- **Pour un compromis** : Choisissez selon vos besoins

## ⚠️ Notes importantes

1. **EfficientNet-B7 est plus lent** : Attendez-vous à ce qu'il soit 3-5x plus lent que ResNet50 sur CPU

2. **GPU recommandé** : EfficientNet-B7 bénéficie grandement d'un GPU

3. **Temps d'exécution** : Le benchmark peut prendre 5-10 minutes selon votre matériel

4. **Résultats variables** : Les résultats peuvent varier selon le matériel (CPU vs GPU)

## 🔄 Réexécuter après entraînement

Si EfficientNet-B7 n'était pas encore entraîné lors de la première exécution :

1. Attendez la fin de l'entraînement EfficientNet-B7
2. Réexécutez le script : `python scripts/benchmark_models.py`
3. Les résultats complets seront générés

## 📝 Pour votre présentation

Les résultats du benchmark peuvent être utilisés pour :

- **Justifier le choix du modèle** : Montrer pourquoi vous avez choisi ResNet50 ou EfficientNet-B7
- **Démontrer l'optimisation** : Montrer que vous avez testé plusieurs architectures
- **Comparer les performances** : Tableaux et graphiques pour votre rapport










