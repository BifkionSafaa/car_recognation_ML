# 🗄️ Base de Données - Guide d'Installation

## 📋 Vue d'ensemble

Le projet supporte deux types de bases de données :
- **SQLite** : Base locale simple (par défaut, pour développement)
- **PostgreSQL** : Base de données complète (production, avec users)

## 🚀 Installation PostgreSQL

### Étape 1 : Installer PostgreSQL

**Windows :**
```bash
# Télécharger depuis https://www.postgresql.org/download/windows/
# Ou utiliser Chocolatey
choco install postgresql
```

**Linux :**
```bash
sudo apt-get install postgresql postgresql-contrib
```

**macOS :**
```bash
brew install postgresql
```

### Étape 2 : Créer la base de données

```bash
# Se connecter à PostgreSQL
psql -U postgres

# Créer la base de données
CREATE DATABASE car_recognition;

# Quitter
\q
```

### Étape 3 : Exécuter le script SQL

```bash
# Exécuter le script SQL directement
psql -U postgres -d car_recognition -f scripts/create_postgres_database.sql

# Ou depuis la ligne de commande
psql -U postgres -d car_recognition < scripts/create_postgres_database.sql
```

### Étape 4 : Installer psycopg2 (driver Python)

```bash
pip install psycopg2-binary
```

### Étape 5 : Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet :

```env
DATABASE_TYPE=postgresql
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=ton_mot_de_passe
POSTGRES_DB=car_recognition
```

Ou modifier directement `src/config.py` :

```python
DATABASE_TYPE = "postgresql"
POSTGRES_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "user": "postgres",
    "password": "ton_mot_de_passe",
    "database": "car_recognition",
}
```

## ✅ Vérification

### Tester la connexion

```python
from app.database import DatabaseManager

# Créer une instance (se connecte automatiquement)
db = DatabaseManager()

# Tester une insertion
detection_id = db.insert_detection(
    image_name="test.jpg",
    brand="Toyota",
    model="Camry",
    confidence=0.85
)

print(f"Détection sauvegardée avec ID: {detection_id}")
```

## 🔄 Migration SQLite → PostgreSQL

Si tu as déjà des données dans SQLite :

```python
# Script de migration (à créer si nécessaire)
from app.database import DatabaseManager

# Lire depuis SQLite
sqlite_db = DatabaseManager()  # SQLite par défaut
detections = sqlite_db.get_detection_history(limit=1000)

# Écrire dans PostgreSQL
# (Changer DATABASE_TYPE dans config.py)
postgres_db = DatabaseManager()
for det in detections:
    postgres_db.insert_detection(...)
```

## ⚠️ Notes Importantes

1. **Personne B** créera le code d'authentification et gérera les `user_id`
2. **Personne A** peut utiliser PostgreSQL dès maintenant pour les détections
3. Les tables sont créées une seule fois via le script SQL
4. Plusieurs connexions simultanées sont possibles (pas de conflit)

## 🛠️ Dépannage

### Erreur : "psycopg2 not available"
```bash
pip install psycopg2-binary
```

### Erreur : "connection refused"
- Vérifier que PostgreSQL est démarré
- Vérifier les credentials dans `config.py`

### Erreur : "table does not exist"
- Exécuter le script SQL : `scripts/create_postgres_database.sql`



