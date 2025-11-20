"""
Script de test pour vérifier la connexion PostgreSQL
"""
import sys
import os
from pathlib import Path

# Configurer l'encodage UTF-8 pour Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Ajouter le répertoire racine au path
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

from src.config import DATABASE_TYPE, POSTGRES_CONFIG
from app.database import DatabaseManager

def test_connection():
    """Teste la connexion a PostgreSQL"""
    print("=" * 50)
    print("Test de connexion PostgreSQL")
    print("=" * 50)
    
    print(f"\n[INFO] Type de base de donnees configure : {DATABASE_TYPE}")
    
    if DATABASE_TYPE != "postgresql":
        print("\n[ATTENTION] DATABASE_TYPE n'est pas 'postgresql'")
        print("   Modifie .env ou src/config.py pour utiliser PostgreSQL")
        return False
    
    print(f"\n[CONFIG] Configuration PostgreSQL :")
    print(f"   Host: {POSTGRES_CONFIG['host']}")
    print(f"   Port: {POSTGRES_CONFIG['port']}")
    print(f"   User: {POSTGRES_CONFIG['user']}")
    print(f"   Database: {POSTGRES_CONFIG['database']}")
    print(f"   Password: {'*' * len(POSTGRES_CONFIG['password']) if POSTGRES_CONFIG['password'] else '(vide)'}")
    
    try:
        print("\n[TEST] Tentative de connexion...")
        # Test direct de connexion d'abord
        try:
            import psycopg2
            test_conn = psycopg2.connect(**POSTGRES_CONFIG)
            test_conn.close()
            print("[OK] Connexion directe reussie !")
        except psycopg2.OperationalError as e:
            print(f"[ERREUR] Echec de connexion directe : {e}")
            print("\n[ASTUCE] Verifie le mot de passe dans .env")
            return False
        
        # Maintenant test avec DatabaseManager
        db = DatabaseManager()
        print("[OK] DatabaseManager initialise !")
        
        # Test d'une requête simple
        print("\n[TEST] Test de requete...")
        conn = db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM detections;")
        count = cursor.fetchone()[0]
        print(f"[OK] Requete reussie ! Nombre de detections : {count}")
        cursor.close()
        conn.close()
        
        # Test d'insertion (optionnel)
        print("\n[TEST] Test d'insertion...")
        test_id = db.insert_detection(
            image_name="test_connection.jpg",
            brand="Test",
            model="Connection",
            confidence=0.99
        )
        print(f"[OK] Insertion reussie ! ID : {test_id}")
        
        # Nettoyer le test
        conn = db._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM detections WHERE original_filename = 'test_connection.jpg';")
        conn.commit()
        cursor.close()
        conn.close()
        print("[OK] Donnees de test supprimees")
        
        print("\n" + "=" * 50)
        print("[SUCCESS] TOUS LES TESTS SONT PASSES !")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n[ERREUR] {e}")
        print("\n[ASTUCE] Verifie :")
        print("   1. PostgreSQL est demarre")
        print("   2. Les credentials dans .env sont corrects")
        print("   3. La base 'car_recognition' existe")
        print("   4. Les tables sont creees (script SQL execute)")
        print("   5. psycopg2-binary est installe : pip install psycopg2-binary")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

