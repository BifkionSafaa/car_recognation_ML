# 🏗️ Architecture du Système

## Vue d'ensemble

Le système de reconnaissance de voitures est composé de plusieurs modules interconnectés qui travaillent ensemble pour détecter, classifier et fournir des informations sur les voitures.

## Architecture générale

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Interface                       │
│  (app/app.py, detection.py, chatbot.py, dashboard.py)      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              ML Pipeline Orchestrator                       │
│     (src/ml_pipeline/pipeline_orchestrator.py)              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Cache        │  │ Performance  │  │ Device       │     │
│  │ Manager      │  │ Monitor      │  │ Optimizer    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└──────┬──────────────────────┬───────────────────────────────┘
       │                      │
       ▼                      ▼
┌──────────────┐    ┌──────────────────────┐
│ YOLO Engine  │───▶│  CNN Classifier      │
│ (Detection)  │    │  (Classification)    │
└──────────────┘    └──────────────────────┘
       │                      │
       └──────────┬───────────┘
                  ▼
         ┌─────────────────┐
         │  Results        │
         │  (Detections +  │
         │   Classifications)│
         └─────────────────┘
```

## Modules principaux

### 1. Interface Streamlit (`app/`)

**Responsabilité** : Interface utilisateur web

**Structure** :
- `app.py` : Application principale et routing
- `detection.py` : Page de détection d'images
- `chatbot.py` : Interface chatbot
- `dashboard.py` : Dashboard analytics
- `reports.py` : Gestion des rapports PDF
- `components/` : Composants UI réutilisables

**Flux** :
1. Utilisateur upload une image → `detection.py`
2. `detection.py` appelle `PredictionPipeline`
3. Résultats affichés à l'utilisateur

---

### 2. Pipeline ML (`src/ml_pipeline/`)

**Responsabilité** : Orchestration du pipeline ML complet

**Composants** :

#### `pipeline_orchestrator.py`
- Coordonne YOLO + CNN
- Gère le cache
- Monitor les performances
- Format les résultats

#### `cache_manager.py`
- Cache les résultats de détection
- Réduit les calculs redondants
- Gère TTL (Time To Live)

#### `performance_monitor.py`
- Mesure latence
- Track erreurs
- Statistiques de performance

#### `device_optimizer.py`
- Détecte GPU/CPU automatiquement
- Optimise configuration selon hardware

**Flux** :
```
Image → Cache Check → YOLO Detection → CNN Classification → Format Results → Cache
```

---

### 3. YOLO Engine (`src/yolo_engine.py`)

**Responsabilité** : Détection de voitures dans les images

**Fonctionnalités** :
- Détection avec YOLOv8
- Extraction des régions de voitures
- Dessin des bounding boxes

**Input** : Image (numpy array)
**Output** : Liste de détections avec bounding boxes

---

### 4. CNN Classifier (`src/cnn_classifier.py`)

**Responsabilité** : Classification des voitures (marque/modèle)

**Fonctionnalités** :
- Classification avec CNN (ResNet50/EfficientNet)
- Support 196 classes (Stanford Cars)
- Batch processing

**Input** : Image de voiture (numpy array)
**Output** : `{'brand': str, 'model': str, 'confidence': float}`

---

### 5. Chatbot (`src/chatbot/`)

**Responsabilité** : Système de chatbot intelligent

**Structure** :
- `chatbot_core.py` : Cœur du chatbot
- `router.py` : Routing des messages
- `intent_detector.py` : Détection d'intention
- `semantic_intent_detector.py` : Détection sémantique
- `handlers/` : Handlers pour chaque type d'intention
- `recommendation_engine.py` : Moteur de recommandations
- `repair_engine.py` : Diagnostic pannes

**Flux** :
```
Message → Intent Detection → Router → Handler → Response
```

---

### 6. Analytics (`src/analytics/`)

**Responsabilité** : Analyses prédictives et insights

**Composants** :
- `predictive_analytics.py` : Prédictions (volume, tendances)
- `pattern_detector.py` : Détection de patterns
- `insights_generator.py` : Génération d'insights automatiques

---

### 7. Report Generator (`src/report_generator.py`)

**Responsabilité** : Génération de rapports PDF

**Fonctionnalités** :
- Génération PDF professionnel
- Inclusion images et métriques
- Sauvegarde dans base de données

---

## Flux de données

### Détection d'image

```
1. Utilisateur upload image (app/detection.py)
   ↓
2. PredictionPipeline.process_from_array(image)
   ↓
3. MLPipelineOrchestrator.process_from_array(image)
   ↓
4. Cache check (si hit → retour immédiat)
   ↓
5. YOLOEngine.detect_cars(image) → detections[]
   ↓
6. Pour chaque détection:
   - YOLOEngine.extract_cars() → car_region
   - CNNClassifier.classify(car_region) → classification
   ↓
7. Format results + draw bounding boxes
   ↓
8. Cache results
   ↓
9. Retour à l'utilisateur
```

### Chatbot

```
1. Utilisateur envoie message (app/chatbot.py)
   ↓
2. CarRecognitionChatbot.process_message(message)
   ↓
3. IntentDetector.detect_intent(message)
   ↓
4. ChatbotRouter.route(intent, message)
   ↓
5. Handler spécifique (car_specs_handler, recommendation_handler, etc.)
   ↓
6. Handler génère réponse
   ↓
7. Retour à l'utilisateur
```

## Intégration avec Personne B

### Interfaces fournies à Personne B

1. **Pipeline ML** :
   ```python
   from src.predict import PredictionPipeline
   pipeline = PredictionPipeline()
   result = pipeline.predict_image(image_path)
   ```

2. **Spécifications voitures** :
   - Fichier : `data/external/car_specs.json`
   - Format : `{Brand: {Model: {specs...}}}`

3. **Recommandations** :
   - Fichier : `data/external/car_recommendations.json`
   - Format : Catégories avec critères

### Interfaces utilisées de Personne B

1. **Base de données** :
   - Personne B gère PostgreSQL
   - Personne A lit/écrit via `app/database.py`

2. **Réparations** :
   - Fichier : `data/external/car_repairs.json` (géré par Personne B)

## Configuration

### Fichier principal : `src/config.py`

**Paramètres ML** :
- `CNN_MODEL_PATH` : Chemin modèle CNN
- `YOLO_MODEL_PATH` : Chemin modèle YOLO
- `CNN_INPUT_SIZE` : Taille d'entrée CNN
- `YOLO_CONFIDENCE_THRESHOLD` : Seuil de confiance

**Paramètres Database** :
- `POSTGRES_CONFIG` : Configuration PostgreSQL

**Paramètres Pipeline** :
- `ML_PIPELINE_CONFIG` : Configuration cache, monitoring

## Structure des données

### Résultat de détection

```python
{
    "success": bool,
    "detections": [
        {
            "box": [x1, y1, x2, y2],
            "confidence": float,
            "classification": {
                "brand": str,
                "model": str,
                "confidence": float
            }
        }
    ],
    "result_image": np.ndarray,
    "processing_time": float,
    "cached": bool
}
```

### Résultat chatbot

```python
{
    "response": str,
    "intent": str,
    "entities": {
        "brand": str,
        "model": str,
        ...
    }
}
```

## Performance

### Optimisations

1. **Cache** : Résultats mis en cache pour éviter recalculs
2. **Batch processing** : Traitement par lots pour CNN
3. **Device optimization** : Configuration automatique GPU/CPU
4. **Monitoring** : Suivi des performances en temps réel

### Métriques

- **YOLO** : ~150ms par image
- **CNN** : ~200ms par image (CPU)
- **Pipeline complet** : ~350ms par image (CPU)
- **Cache hit** : ~10ms (retour immédiat)

## Tests

### Structure des tests

- `tests/test_yolo_engine.py` : Tests YOLO
- `tests/test_cnn_classifier.py` : Tests CNN
- `tests/test_pipeline_integration.py` : Tests intégration
- `tests/test_performance.py` : Tests performance
- `tests/test_stress.py` : Tests de stress
- `tests/test_ui_*.py` : Tests interface

### Exécution

```bash
# Tous les tests
pytest tests/ -v

# Tests ML uniquement
pytest tests/test_*_engine.py tests/test_*_classifier.py -v

# Tests UI uniquement
python scripts/run_ui_tests.py
```

## Dépendances principales

- **TensorFlow/Keras** : CNN classification
- **Ultralytics YOLO** : Détection d'objets
- **Streamlit** : Interface web
- **PostgreSQL** : Base de données (via Personne B)
- **ReportLab** : Génération PDF
- **Plotly** : Visualisations avancées



