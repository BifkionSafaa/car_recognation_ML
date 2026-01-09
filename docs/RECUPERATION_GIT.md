# Guide de Récupération Git

## Problème
Les commandes `git fetch` et `git checkout` ont causé des duplications de code et des conflits de merge non résolus.

## Solutions pour Récupérer votre Travail

### 1. Utiliser le Script de Récupération

```bash
python scripts/recover_git_state.py
```

Ce script affichera :
- L'historique des références (reflog)
- Les commits récents
- Les branches disponibles
- Les stashes (sauvegardes temporaires)

### 2. Méthodes de Récupération

#### Option A : Revenir à un Commit Précédent (RECOMMANDÉ)

**Étape 1 : Identifier le commit avant les problèmes**
```bash
git reflog
# Cherchez le commit juste avant vos commandes fetch/checkout
```

**Étape 2 : Créer une branche de sauvegarde (IMPORTANT !)**
```bash
git branch backup-avant-recovery
```

**Étape 3 : Revenir au commit précédent**
```bash
git reset --hard <hash_du_commit>
# ou
git reset --hard HEAD@{n}  # n = nombre d'actions en arrière
```

#### Option B : Créer une Nouvelle Branche depuis un Commit Précédent (PLUS SÛR)

Cette méthode garde votre état actuel ET récupère l'ancien :

```bash
# 1. Créer une branche depuis un commit précédent
git checkout -b recovery <hash_du_commit>

# 2. Vérifier que c'est bien l'état souhaité
git log --oneline -5

# 3. Si c'est bon, fusionner dans votre branche principale
git checkout main  # ou master
git merge recovery
```

#### Option C : Récupérer depuis un Stash

Si vous aviez fait un stash avant :

```bash
# Lister les stashes
git stash list

# Appliquer un stash
git stash apply stash@{0}
```

### 3. Commandes Utiles

#### Voir l'historique complet
```bash
git reflog --all -50
```

#### Voir les commits avec dates
```bash
git log --oneline --all --graph --decorate -30
```

#### Voir les différences entre deux commits
```bash
git diff <commit1> <commit2>
```

#### Voir les fichiers modifiés à un commit
```bash
git show --name-only <commit>
```

### 4. Prévention Future

#### Avant de faire des opérations Git risquées :

1. **Créer une branche de sauvegarde**
   ```bash
   git branch backup-$(date +%Y%m%d-%H%M%S)
   ```

2. **Faire un stash**
   ```bash
   git stash save "backup avant fetch/checkout"
   ```

3. **Vérifier l'état avant**
   ```bash
   git status
   git log --oneline -5
   ```

4. **Après fetch/checkout, vérifier les conflits**
   ```bash
   git status
   # Si conflits, les résoudre AVANT de continuer
   ```

### 5. Résolution des Conflits de Merge

Si vous avez des conflits non résolus :

```bash
# 1. Voir les fichiers en conflit
git status

# 2. Ouvrir chaque fichier et chercher les marqueurs :
#    <<<<<<< HEAD
#    =======
#    >>>>>>>

# 3. Résoudre manuellement ou utiliser un outil
git mergetool

# 4. Après résolution, marquer comme résolu
git add <fichier>
git commit
```

### 6. Si Rien ne Fonctionne

Si vous ne trouvez pas votre travail dans Git :

1. **Vérifier les fichiers temporaires**
   - Cherchez des fichiers `.bak`, `.old`, `~` dans votre projet
   - Vérifiez la corbeille de Windows

2. **Vérifier les éditeurs**
   - Certains éditeurs gardent un historique local (VS Code, PyCharm)
   - Vérifiez l'historique local de votre IDE

3. **Vérifier les backups automatiques**
   - Windows File History
   - OneDrive / Dropbox (si activé)

## Exemple Complet

```bash
# 1. Voir l'historique
python scripts/recover_git_state.py

# 2. Identifier le commit avant les problèmes (ex: abc1234)
git log --oneline -20

# 3. Créer une sauvegarde
git branch backup-20241220

# 4. Revenir au commit précédent
git reset --hard abc1234

# 5. Vérifier que tout est OK
git status
python -m py_compile app/app.py  # Tester la syntaxe

# 6. Si tout est bon, continuer
# Si problème, revenir à la sauvegarde:
# git checkout backup-20241220
```

## Notes Importantes

⚠️ **ATTENTION** : `git reset --hard` supprime définitivement les changements non commités !

✅ **TOUJOURS** créer une branche de sauvegarde avant de faire un reset

✅ **TOUJOURS** vérifier l'état avec `git status` et `git log` avant de faire des opérations

✅ Si vous n'êtes pas sûr, utilisez `git checkout -b recovery` au lieu de `git reset --hard`






