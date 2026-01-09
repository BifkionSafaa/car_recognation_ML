# Guide de Prévention des Duplications de Code

## Problème Identifié

Des duplications de code (classes, méthodes, lignes orphelines) apparaissent régulièrement dans les fichiers Python, causant des erreurs de syntaxe.

## Causes Possibles

### 1. **PyCharm Auto-Save / Merge**
PyCharm peut parfois créer des duplications lors de:
- Auto-save avec conflits non résolus
- Merge automatique de branches Git
- Récupération de fichiers après crash

### 2. **Git Merge Conflicts**
Lors de merges Git, si les conflits ne sont pas correctement résolus, du code peut être dupliqué.

### 3. **Copier-Coller Accidentel**
Du code peut être dupliqué par erreur lors d'éditions manuelles.

## Solutions Préventives

### ✅ Vérification Avant Commit

Exécutez ce script avant chaque commit:

```bash
python scripts/detect_duplications.py
```

### ✅ Vérification de Syntaxe

Exécutez ce script pour vérifier la syntaxe:

```bash
python scripts/test_syntax_only.py
```

### ✅ Configuration PyCharm

1. **Désactiver Auto-Save si nécessaire:**
   - File → Settings → Appearance & Behavior → System Settings
   - Décochez "Save files automatically"

2. **Vérifier les paramètres Git:**
   - File → Settings → Version Control → Git
   - Assurez-vous que "Merge tool" est correctement configuré

3. **Activer les inspections:**
   - File → Settings → Editor → Inspections
   - Activez "Duplicated code" detection

### ✅ Bonnes Pratiques

1. **Avant de modifier un fichier:**
   - Vérifiez qu'il n'y a pas de duplications: `python scripts/detect_duplications.py`
   - Vérifiez la syntaxe: `python scripts/test_syntax_only.py`

2. **Avant un commit Git:**
   - Vérifiez les changements: `git diff`
   - Vérifiez qu'il n'y a pas de duplications
   - Testez la syntaxe

3. **Après un merge Git:**
   - Vérifiez immédiatement les fichiers modifiés
   - Exécutez les scripts de vérification

4. **Si vous voyez des erreurs de syntaxe:**
   - Ne modifiez pas le fichier manuellement
   - Exécutez d'abord: `python scripts/detect_duplications.py`
   - Corrigez les duplications détectées

## Scripts Disponibles

- `scripts/detect_duplications.py` - Détecte les duplications de code
- `scripts/test_syntax_only.py` - Vérifie la syntaxe Python
- `scripts/test_all_handlers.py` - Teste tous les handlers
- `scripts/test_all_imports.py` - Teste tous les imports

## Actions Immédiates

Si vous voyez des erreurs de syntaxe:

1. **Arrêtez l'application** (si elle tourne)
2. **Exécutez:** `python scripts/detect_duplications.py`
3. **Corrigez les duplications détectées**
4. **Vérifiez:** `python scripts/test_syntax_only.py`
5. **Relancez l'application**

## Fichiers à Surveiller

Ces fichiers ont été sujets à des duplications:

- `app/core/state_manager.py`
- `app/detection.py`
- `src/ml_pipeline/device_optimizer.py`
- `src/ml_pipeline/pipeline_orchestrator.py`
- `src/chatbot/semantic_intent_detector.py`
- `src/chatbot/semantic_understanding.py`
- `src/chatbot/criteria_extractor.py`
- `src/chatbot/handlers/*.py` (tous les handlers)

## Contact

Si le problème persiste, vérifiez:
1. Les logs PyCharm (Help → Show Log in Explorer)
2. L'historique Git pour voir quand les duplications apparaissent
3. Les processus en arrière-plan qui pourraient modifier les fichiers






