# 📓 Guide d'Utilisation de Jupyter Notebook

## 🚀 Installation et Démarrage

### 1. Installer Jupyter Notebook

Si vous utilisez un environnement virtuel (recommandé) :

```bash
# Activer l'environnement virtuel
venv\Scripts\activate  # Windows
# ou
source venv/bin/activate  # Linux/Mac

# Installer Jupyter
pip install jupyter notebook

# Ou installer avec les dépendances du projet
pip install -r requirements.txt
```

### 2. Lancer Jupyter Notebook

```bash
# Depuis la racine du projet
jupyter notebook
```

Cela ouvre Jupyter dans votre navigateur (généralement à `http://localhost:8888`)

### 3. Ouvrir le Notebook d'Entraînement

1. Dans Jupyter, naviguez vers le dossier `notebooks/`
2. Cliquez sur `03_train_cnn.ipynb`
3. Le notebook s'ouvre dans un nouvel onglet

---

## 📖 Comment Utiliser Jupyter Notebook

### Interface de Base

- **Cellules** : Le notebook est composé de cellules (code ou markdown)
- **Exécuter** : Cliquez sur une cellule et appuyez sur `Shift + Enter` pour l'exécuter
- **Types de cellules** :
  - **Code** : Contient du Python (icône `In [ ]`)
  - **Markdown** : Contient du texte formaté (titre, explications)

### Raccourcis Clavier Utiles

| Raccourci | Action |
|-----------|--------|
| `Shift + Enter` | Exécuter la cellule et passer à la suivante |
| `Ctrl + Enter` | Exécuter la cellule (reste sur la même) |
| `A` | Insérer une cellule au-dessus |
| `B` | Insérer une cellule en-dessous |
| `DD` (appuyer D deux fois) | Supprimer la cellule |
| `M` | Convertir en cellule Markdown |
| `Y` | Convertir en cellule Code |
| `Ctrl + S` | Sauvegarder le notebook |

### Menu Principal

- **File** : Ouvrir, sauvegarder, télécharger
- **Edit** : Couper, copier, coller des cellules
- **View** : Afficher/masquer les éléments
- **Insert** : Insérer des cellules
- **Cell** : Exécuter des cellules (Run All, Run All Above, etc.)
- **Kernel** : Redémarrer le kernel, interrompre, etc.

---

## 🎯 Utilisation du Notebook d'Entraînement CNN

### Étape par Étape

#### 1. Exécuter les Imports (Cellule 1)

Cliquez sur la première cellule de code et appuyez sur `Shift + Enter`.

**Ce qui se passe** :
- Importe toutes les bibliothèques nécessaires
- Vérifie la version de TensorFlow
- Vérifie si GPU est disponible

**Résultat attendu** :
```
✅ Imports terminés
TensorFlow version: 2.x.x
GPU disponible: [PhysicalDevice(name='/physical_device:GPU:0', ...)]
```

#### 2. Vérifier le Dataset (Cellule 2)

Exécutez cette cellule pour vérifier que le dataset Stanford Cars est présent.

**Si le dataset n'est pas trouvé** :
- Téléchargez-le depuis : http://ai.stanford.edu/~jkrause/cars/car_dataset.html
- Extrayez-le dans `data/dataset_cars/`

#### 3. Créer le Modèle (Cellule 3)

Cette cellule :
- Télécharge automatiquement ResNet50 pré-entraîné (première fois seulement)
- Crée le modèle avec vos couches personnalisées
- Affiche l'architecture

**⚠️ Première exécution** : Le téléchargement de ResNet50 peut prendre quelques minutes (fichier ~100 MB)

#### 4. Préparer les Données (Cellule 4)

Configure la data augmentation et crée les générateurs de données.

**Important** : Adaptez le code si votre structure de dataset est différente.

#### 5. Configurer les Callbacks (Cellule 5)

Configure les callbacks pour améliorer l'entraînement (early stopping, etc.)

#### 6. Entraîner le Modèle (Cellule 6)

**⚠️ IMPORTANT** : Cette cellule est commentée par défaut.

**Pour démarrer l'entraînement** :
1. Cliquez sur la cellule
2. Trouvez la ligne `# history = model.fit(...)`
3. Décommentez-la (enlevez le `#`)
4. Exécutez la cellule

**Temps d'entraînement** :
- CPU : 6-12 heures
- GPU : 2-4 heures

**Pendant l'entraînement** :
- Vous verrez la progression epoch par epoch
- Le modèle sera sauvegardé automatiquement si meilleur
- L'entraînement peut s'arrêter automatiquement (early stopping)

#### 7. Visualiser les Résultats (Cellule 7)

**Après l'entraînement** :
1. Décommentez le code dans cette cellule
2. Exécutez-la pour voir les graphiques

#### 8. Évaluer sur le Test Set (Cellule 8)

Décommentez et exécutez pour évaluer le modèle final.

#### 9. Sauvegarder le Modèle (Cellule 9)

Le modèle est déjà sauvegardé par ModelCheckpoint, mais vous pouvez le sauvegarder à nouveau ici.

---

## 💡 Conseils et Bonnes Pratiques

### 1. Exécution Séquentielle

**Toujours exécuter les cellules dans l'ordre** :
- Les cellules dépendent les unes des autres
- Si vous sautez une cellule, vous aurez des erreurs

### 2. Redémarrer le Kernel

Si vous avez des erreurs ou voulez recommencer :
- Menu : `Kernel` → `Restart & Clear Output`
- Ou : `Kernel` → `Restart` (garde les sorties)

### 3. Interrompre l'Entraînement

Si l'entraînement prend trop de temps :
- Menu : `Kernel` → `Interrupt`
- Ou bouton "Interrupt" dans la barre d'outils

### 4. Sauvegarder Régulièrement

- Jupyter sauvegarde automatiquement, mais sauvegardez manuellement aussi (`Ctrl + S`)
- Les sorties sont sauvegardées avec le notebook

### 5. Exécuter Toutes les Cellules

Pour exécuter tout le notebook d'un coup :
- Menu : `Cell` → `Run All`
- Utile après avoir redémarré le kernel

---

## 🐛 Résolution de Problèmes

### Erreur : "ModuleNotFoundError"

**Solution** :
```bash
# Installer les dépendances
pip install -r requirements.txt
```

### Erreur : "CUDA out of memory"

**Solution** :
- Réduisez `CNN_BATCH_SIZE` dans `src/config.py` (ex: 16 au lieu de 32)
- Redémarrez le kernel et réexécutez

### Erreur : "Dataset not found"

**Solution** :
- Vérifiez que le dataset Stanford Cars est dans `data/dataset_cars/`
- Adaptez les chemins dans `src/config.py` si nécessaire

### Le Notebook est Lent

**Solutions** :
- Utilisez GPU si disponible
- Réduisez la taille du batch
- Réduisez le nombre d'epochs pour tester

---

## 📊 Comprendre les Sorties

### Pendant l'Entraînement

```
Epoch 1/50
255/255 [==============================] - 120s 470ms/step - loss: 4.2341 - accuracy: 0.1234 - val_loss: 3.4567 - val_accuracy: 0.2345
```

- **Epoch** : Nombre d'itérations sur tout le dataset
- **loss** : Erreur d'entraînement (plus bas = mieux)
- **accuracy** : Précision d'entraînement (plus haut = mieux)
- **val_loss / val_accuracy** : Métriques sur validation

### Callbacks

- **EarlyStopping** : Arrête si pas d'amélioration pendant 15 epochs
- **ReduceLROnPlateau** : Réduit le learning rate si plateau
- **ModelCheckpoint** : Sauvegarde le meilleur modèle automatiquement

---

## ✅ Checklist Avant d'Entraîner

- [ ] Dataset Stanford Cars téléchargé et extrait
- [ ] Toutes les dépendances installées (`pip install -r requirements.txt`)
- [ ] GPU configuré (optionnel mais recommandé)
- [ ] Cellules 1-5 exécutées sans erreur
- [ ] Code d'entraînement décommenté dans la cellule 6
- [ ] Prêt à attendre 2-4 heures (GPU) ou 6-12 heures (CPU)

---

## 🎓 Ressources Supplémentaires

- **Documentation Jupyter** : https://jupyter-notebook.readthedocs.io/
- **TensorFlow/Keras** : https://www.tensorflow.org/guide/keras
- **Transfer Learning** : https://www.tensorflow.org/tutorials/images/transfer_learning

---

## 📝 Notes Importantes

1. **Première exécution** : ResNet50 sera téléchargé (~100 MB)
2. **Sauvegarde automatique** : Le meilleur modèle est sauvegardé automatiquement
3. **Interruption** : Vous pouvez interrompre et reprendre plus tard
4. **GPU recommandé** : L'entraînement est beaucoup plus rapide avec GPU

Bon entraînement ! 🚀



