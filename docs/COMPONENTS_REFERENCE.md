# 📚 Référence des Composants UI

Ce document décrit tous les composants UI réutilisables disponibles dans l'application.

## 📋 Table des matières

1. [Composants de base](#composants-de-base)
2. [Composants de métriques](#composants-de-métriques)
3. [Composants de boutons](#composants-de-boutons)
4. [Composants de chargement](#composants-de-chargement)
5. [Composants d'alerte](#composants-dalerte)
6. [Composants de tableaux](#composants-de-tableaux)

---

## Composants de base

### `render_header(title, subtitle)`

Affiche un en-tête stylisé pour la page.

**Paramètres:**
- `title` (str, optionnel): Titre personnalisé
- `subtitle` (str, optionnel): Sous-titre personnalisé

**Exemple:**
```python
from app.components import render_header

render_header("Détection de voitures", "Système de reconnaissance IA")
```

---

### `render_sidebar()`

Affiche la barre latérale de navigation.

**Exemple:**
```python
from app.components import render_sidebar

with st.sidebar:
    render_sidebar()
```

---

### `render_feature_card(icon, title, description, col)`

Affiche une carte de fonctionnalité.

**Paramètres:**
- `icon` (str): Emoji ou texte d'icône
- `title` (str): Titre de la carte
- `description` (str): Description
- `col` (Streamlit column, optionnel): Colonne Streamlit

**Exemple:**
```python
from app.components import render_feature_card

col1, col2, col3 = st.columns(3)
render_feature_card("🚗", "Détection", "Détecte les voitures", col1)
render_feature_card("📊", "Analytics", "Statistiques", col2)
```

---

## Composants de métriques

### `render_metric_card(label, value, icon, trend, color, col)`

Affiche une carte de métrique avec valeur et label.

**Paramètres:**
- `label` (str): Label de la métrique
- `value` (str|int|float): Valeur de la métrique
- `icon` (str, optionnel): Emoji d'icône (défaut: "📊")
- `trend` (str, optionnel): Indicateur de tendance ("up", "down", ou None)
- `color` (str, optionnel): Couleur personnalisée (code hex)
- `col` (Streamlit column, optionnel): Colonne Streamlit

**Exemple:**
```python
from app.components import render_metric_card

col1, col2 = st.columns(2)
render_metric_card("Total détections", 150, "🚗", trend="up", col=col1)
render_metric_card("Précision", 85.5, "🎯", col=col2)
```

---

### `render_simple_metric(label, value, col)`

Affiche une métrique simple (style minimal).

**Paramètres:**
- `label` (str): Label de la métrique
- `value` (str|int|float): Valeur
- `col` (Streamlit column, optionnel): Colonne Streamlit

**Exemple:**
```python
from app.components import render_simple_metric

render_simple_metric("Temps de traitement", "2.5s")
```

---

## Composants de boutons

### `render_primary_button(label, key, icon, on_click, use_container_width)`

Affiche un bouton principal stylisé.

**Paramètres:**
- `label` (str): Label du bouton
- `key` (str): Clé unique du bouton
- `icon` (str, optionnel): Emoji d'icône
- `on_click` (callable, optionnel): Fonction de callback
- `use_container_width` (bool): Utiliser toute la largeur (défaut: True)

**Exemple:**
```python
from app.components import render_primary_button

if render_primary_button("Télécharger", "btn_download", "⬇️"):
    download_file()
```

---

### `render_secondary_button(label, key, icon, on_click, use_container_width)`

Affiche un bouton secondaire.

**Paramètres:**
- `label` (str): Label du bouton
- `key` (str): Clé unique
- `icon` (str, optionnel): Emoji d'icône
- `on_click` (callable, optionnel): Fonction de callback
- `use_container_width` (bool): Utiliser toute la largeur (défaut: False)

**Exemple:**
```python
from app.components import render_secondary_button

if render_secondary_button("Annuler", "btn_cancel", "❌"):
    cancel_action()
```

---

### `render_icon_button(icon, tooltip, key, on_click)`

Affiche un bouton avec icône uniquement.

**Paramètres:**
- `icon` (str): Emoji ou texte d'icône
- `tooltip` (str): Texte du tooltip
- `key` (str): Clé unique
- `on_click` (callable, optionnel): Fonction de callback

**Exemple:**
```python
from app.components import render_icon_button

if render_icon_button("🗑️", "Supprimer", "btn_delete"):
    delete_item()
```

---

## Composants de chargement

### `render_loading_spinner(message)`

Affiche un spinner de chargement.

**Paramètres:**
- `message` (str): Message de chargement (défaut: "Chargement...")

**Exemple:**
```python
from app.components import render_loading_spinner

with render_loading_spinner("Traitement de l'image..."):
    result = process_image()
```

---

### `render_progress_bar(progress, message)`

Affiche une barre de progression.

**Paramètres:**
- `progress` (float): Valeur de progression (0.0 à 1.0)
- `message` (str, optionnel): Message de progression

**Exemple:**
```python
from app.components import render_progress_bar

for i in range(100):
    render_progress_bar(i/100, f"{i}% complété")
```

---

### `render_loading_placeholder(message)`

Affiche un placeholder de chargement (pour opérations async).

**Paramètres:**
- `message` (str): Message de chargement

**Exemple:**
```python
from app.components import render_loading_placeholder

placeholder = render_loading_placeholder("Analyse en cours...")
# Do work
result = analyze_data()
placeholder.empty()
st.write(result)
```

---

## Composants d'alerte

### `render_success_alert(message, title)`

Affiche une alerte de succès.

**Paramètres:**
- `message` (str): Message d'alerte
- `title` (str, optionnel): Titre de l'alerte

**Exemple:**
```python
from app.components import render_success_alert

render_success_alert("Image téléchargée avec succès!")
```

---

### `render_error_alert(message, title)`

Affiche une alerte d'erreur.

**Paramètres:**
- `message` (str): Message d'erreur
- `title` (str, optionnel): Titre de l'alerte

**Exemple:**
```python
from app.components import render_error_alert

render_error_alert("Erreur lors du téléchargement")
```

---

### `render_warning_alert(message, title)`

Affiche une alerte d'avertissement.

**Paramètres:**
- `message` (str): Message d'avertissement
- `title` (str, optionnel): Titre de l'alerte

**Exemple:**
```python
from app.components import render_warning_alert

render_warning_alert("Fichier volumineux, traitement peut être lent")
```

---

### `render_info_alert(message, title)`

Affiche une alerte d'information.

**Paramètres:**
- `message` (str): Message d'information
- `title` (str, optionnel): Titre de l'alerte

**Exemple:**
```python
from app.components import render_info_alert

render_info_alert("Utilisez des images de bonne qualité pour de meilleurs résultats")
```

---

### `render_custom_alert(message, alert_type, icon, title)`

Affiche une alerte personnalisée.

**Paramètres:**
- `message` (str): Message d'alerte
- `alert_type` (str): Type d'alerte ("success", "error", "warning", "info")
- `icon` (str): Emoji d'icône
- `title` (str, optionnel): Titre de l'alerte

**Exemple:**
```python
from app.components import render_custom_alert

render_custom_alert("Nouvelle fonctionnalité disponible!", "success", "🎉")
```

---

## Composants de tableaux

### `render_data_table(data, title, show_index, height)`

Affiche un tableau de données stylisé.

**Paramètres:**
- `data` (DataFrame|List[Dict]): Données à afficher
- `title` (str, optionnel): Titre du tableau
- `show_index` (bool): Afficher l'index (défaut: False)
- `height` (int, optionnel): Hauteur du tableau en pixels

**Exemple:**
```python
import pandas as pd
from app.components import render_data_table

df = pd.DataFrame({
    "Nom": ["Toyota", "BMW"],
    "Modèle": ["Camry", "X5"],
    "Prix": [25000, 50000]
})
render_data_table(df, "Liste des voitures")
```

---

### `render_simple_table(data, columns)`

Affiche un tableau simple (alternative à dataframe).

**Paramètres:**
- `data` (List[Dict]): Liste de dictionnaires
- `columns` (List[str], optionnel): Ordre des colonnes

**Exemple:**
```python
from app.components import render_simple_table

data = [
    {"Nom": "Toyota", "Prix": "25000"},
    {"Nom": "BMW", "Prix": "50000"}
]
render_simple_table(data)
```

---

## 💡 Bonnes pratiques

1. **Import centralisé**: Utilisez `from app.components import ...` pour importer tous les composants
2. **Clés uniques**: Toujours fournir une `key` unique pour les boutons
3. **Colonnes**: Utilisez les colonnes Streamlit pour organiser les composants
4. **Cohérence**: Utilisez les composants au lieu de créer du HTML personnalisé

---

## 📝 Exemple complet

```python
import streamlit as st
from app.components import (
    render_metric_card,
    render_primary_button,
    render_loading_spinner,
    render_success_alert,
    render_data_table
)
import pandas as pd

# Métriques
col1, col2, col3 = st.columns(3)
render_metric_card("Total", 150, "🚗", col=col1)
render_metric_card("Précision", 85.5, "🎯", col=col2)
render_metric_card("Temps", "2.5s", "⏱️", col=col3)

# Bouton
if render_primary_button("Analyser", "btn_analyze", "🔍"):
    with render_loading_spinner("Analyse en cours..."):
        result = analyze()
    render_success_alert("Analyse terminée!")

# Tableau
df = pd.DataFrame({"Voiture": ["Toyota", "BMW"], "Score": [0.95, 0.87]})
render_data_table(df, "Résultats")
```










