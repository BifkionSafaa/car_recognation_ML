"""
Database management for the Car Recognition system
Uses PostgreSQL exclusively
"""
from typing import List, Tuple, Optional, Dict, Any
import hashlib
import secrets
import uuid
from src.config import POSTGRES_CONFIG
from src.logger import setup_logger

logger = setup_logger(__name__)

# Import psycopg2 for PostgreSQL (required)
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    logger.error("psycopg2 not installed. PostgreSQL is required. Install with: pip install psycopg2-binary")
    raise ImportError("psycopg2 is required. Install with: pip install psycopg2-binary")

class DatabaseManager:
    """Manage database operations using PostgreSQL"""
    
    def __init__(self):
        # PostgreSQL tables are created via SQL script, not here
        logger.info("Using PostgreSQL database. Make sure tables are created using scripts/create_postgres_database.sql")
        # Test connection on initialization
        try:
            conn = self._get_connection()
            conn.close()
            logger.info("✅ Database connection test successful")
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            logger.warning("DatabaseManager initialized but connection may fail. Check PostgreSQL configuration.")
            # Don't raise exception, allow graceful degradation
    
    def _get_connection(self):
        """Get PostgreSQL database connection"""
        return psycopg2.connect(**POSTGRES_CONFIG)
    
    # ============================================
    # 🔐 AUTHENTICATION METHODS
    # ============================================
    
    def _hash_password(self, password: str) -> str:
        """Hasher un mot de passe avec salt"""
        salt = secrets.token_hex(16)
        pwd_hash = hashlib.sha256((salt + password).encode()).hexdigest()
        return f"{salt}|{pwd_hash}"
    
    def _verify_password(self, password: str, stored_hash: str) -> bool:
        """Vérifier un mot de passe hashé"""
        try:
            salt, pwd_hash = stored_hash.split("|")
            new_hash = hashlib.sha256((salt + password).encode()).hexdigest()
            return new_hash == pwd_hash
        except:
            return False
    
    def email_exists(self, email: str) -> bool:
        """Vérifier si un email existe déjà"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM users WHERE LOWER(email)=LOWER(%s)", (email,))
            exists = cursor.fetchone() is not None
            conn.close()
            return exists
        except:
            return False
    
    def create_user(self, full_name: str, email: str, password: str) -> dict:
        """Créer un utilisateur avec rôle user par défaut"""
        return self.create_user_with_role(full_name, email, password, "user")
    
    def create_user_with_role(self, full_name: str, email: str, password: str, role: str = "user") -> dict:
        """Créer un utilisateur avec rôle spécifique"""
        try:
            # Vérifier si l'email existe déjà
            if self.email_exists(email):
                return {"error": "Cet email est déjà utilisé!"}
            
            # Hasher le mot de passe
            hashed_pwd = self._hash_password(password)
            
            # Extraire prénom et nom
            name_parts = full_name.strip().split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""
            
            # Déterminer is_admin selon le rôle
            is_admin = (role.lower() == "admin")
            
            # Générer un username
            import re
            username = email.split("@")[0]
            username = re.sub(r'[^a-zA-Z0-9_]', '', username)
            
            if not username:
                username = "user_" + str(uuid.uuid4())[:8]
            
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Vérifier si le username existe déjà
            cursor.execute("SELECT 1 FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                username = f"{username}_{str(uuid.uuid4())[:4]}"
            
            cursor.execute("""
                INSERT INTO users (
                    username, email, password_hash, first_name, last_name,
                    is_admin, is_active
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, username, email, first_name, last_name, is_admin, created_at
            """, (username, email.lower(), hashed_pwd, first_name, last_name, is_admin, True))
            
            user = cursor.fetchone()
            conn.commit()
            conn.close()
            
            return {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "is_admin": user["is_admin"],
                "role": "admin" if user["is_admin"] else "user",
                "created_at": user["created_at"]
            }
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return {"error": str(e)}
    
    def authenticate_user(self, email: str, password: str):
        """Authentifier un utilisateur"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT id, username, email, password_hash, 
                       first_name, last_name, is_admin, is_active
                FROM users WHERE LOWER(email)=LOWER(%s)
            """, (email.lower(),))
            
            user = cursor.fetchone()
            
            if not user:
                conn.close()
                return None
            
            # Vérifier si actif
            if not user["is_active"]:
                conn.close()
                return {"error": "Compte désactivé"}
            
            # Vérifier mot de passe
            if not self._verify_password(password, user["password_hash"]):
                conn.close()
                return None
            
            # Mettre à jour last_login
            cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s", (user["id"],))
            conn.commit()
            conn.close()
            
            return {
                "id": user["id"],
                "email": user["email"],
                "username": user["username"],
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "is_admin": user["is_admin"],
                "role": "admin" if user["is_admin"] else "user"
            }
            
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None
    
    # ============================================
    # 📊 DETECTION METHODS
    # ============================================
    
    def insert_detection(self, image_name: str, brand: str, model: str, confidence: float, 
                        user_id: Optional[int] = None, processing_time: Optional[float] = None,
                        image_width: Optional[int] = None, image_height: Optional[int] = None,
                        image_size: Optional[int] = None, processed_filename: Optional[str] = None,
                        ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> int:
        """
        Insert a car detection record into PostgreSQL
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Use original filename as processed_filename if not provided
            if processed_filename is None:
                processed_filename = image_name
            
            cursor.execute('''
                INSERT INTO detections 
                (user_id, original_filename, processed_filename, image_size, 
                 processing_time, image_width, image_height, 
                 detection_count, avg_confidence, max_confidence,
                 ip_address, user_agent) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            ''', (
                user_id,
                image_name,
                processed_filename,
                image_size,
                processing_time or 0.0,
                image_width,
                image_height,
                1,  # detection_count
                confidence,  # avg_confidence
                confidence,  # max_confidence
                ip_address,
                user_agent
            ))
            detection_id = cursor.fetchone()[0]
            
            conn.commit()
            conn.close()
            return detection_id
        except Exception as e:
            logger.error(f"Error inserting detection: {e}")
            return -1
    
    def insert_detection_detail(self, detection_id: int, bbox: tuple, bbox_confidence: float,
                               predicted_brand: str, predicted_model: str,
                               brand_confidence: float = None, model_confidence: float = None,
                               all_predictions: dict = None) -> int:
        """
        Insert detection detail (bounding box, brand, model) into detection_details table
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Extract bounding box coordinates
            x1, y1, x2, y2 = bbox if len(bbox) == 4 else (0, 0, 0, 0)
            
            # Convert all_predictions to JSON if provided
            all_predictions_json = None
            if all_predictions:
                import json
                all_predictions_json = json.dumps(all_predictions)
            
            cursor.execute('''
                INSERT INTO detection_details 
                (detection_id, bbox_x1, bbox_y1, bbox_x2, bbox_y2, bbox_confidence,
                 predicted_brand, predicted_model, brand_confidence, model_confidence, all_predictions)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            ''', (
                detection_id,
                int(x1), int(y1), int(x2), int(y2),
                float(bbox_confidence),
                predicted_brand,
                predicted_model,
                float(brand_confidence) if brand_confidence is not None else None,
                float(model_confidence) if model_confidence is not None else None,
                all_predictions_json
            ))
            
            detail_id = cursor.fetchone()[0]
            conn.commit()
            conn.close()
            return detail_id
        except Exception as e:
            logger.error(f"Error inserting detection detail: {e}")
            return -1
    
    def insert_chat(self, user_message: str, bot_response: str, intent: str = None,
                    user_id: Optional[int] = None, session_id: Optional[str] = None) -> None:
        """Insert a chat message into PostgreSQL"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO chat_history (user_id, session_id, user_message, bot_response, detected_intent)
                VALUES (%s, %s, %s, %s, %s)
            ''', (user_id, session_id or 'default', user_message, bot_response, intent))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error inserting chat: {e}")
    
    def get_detection_history(self, limit: int = 50, user_id: Optional[int] = None) -> List[Tuple]:
        """Get detection history from PostgreSQL"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if user_id:
                cursor.execute('''
                    SELECT id, original_filename as image_name, 
                           (SELECT predicted_brand FROM detection_details WHERE detection_id = detections.id LIMIT 1) as brand,
                           (SELECT predicted_model FROM detection_details WHERE detection_id = detections.id LIMIT 1) as model,
                           avg_confidence as confidence, created_at as timestamp
                    FROM detections 
                    WHERE user_id = %s
                    ORDER BY created_at DESC LIMIT %s
                ''', (user_id, limit))
            else:
                cursor.execute('''
                    SELECT id, original_filename as image_name,
                           (SELECT predicted_brand FROM detection_details WHERE detection_id = detections.id LIMIT 1) as brand,
                           (SELECT predicted_model FROM detection_details WHERE detection_id = detections.id LIMIT 1) as model,
                           avg_confidence as confidence, created_at as timestamp
                    FROM detections 
                    ORDER BY created_at DESC LIMIT %s
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Error retrieving detection history: {e}")
            return []
    
    def get_chat_history(self, limit: int = 50, user_id: Optional[int] = None) -> List[Tuple]:
        """Get chat history from PostgreSQL"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if user_id:
                cursor.execute('''
                    SELECT user_message, bot_response, detected_intent as intent, created_at as timestamp
                    FROM chat_history 
                    WHERE user_id = %s
                    ORDER BY created_at DESC LIMIT %s
                ''', (user_id, limit))
            else:
                cursor.execute('''
                    SELECT user_message, bot_response, detected_intent as intent, created_at as timestamp
                    FROM chat_history 
                    ORDER BY created_at DESC LIMIT %s
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Error retrieving chat history: {e}")
            return []
    
    def insert_pdf_report(self, detection_id: int, report_filename: str, 
                         report_path: Optional[str] = None, file_size: Optional[int] = None,
                         num_cars_detected: int = 0, language: str = "fr",
                         report_summary: Optional[str] = None,
                         user_id: Optional[int] = None) -> int:
        """
        Insert a PDF report record into PostgreSQL
        
        Returns:
            Report ID if successful, -1 otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO pdf_reports 
                (user_id, detection_id, report_filename, report_path, file_size,
                 num_cars_detected, language, report_summary)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            ''', (
                user_id,
                detection_id,
                report_filename,
                report_path,
                file_size,
                num_cars_detected,
                language,
                report_summary
            ))
            
            report_id = cursor.fetchone()[0]
            conn.commit()
            conn.close()
            return report_id
        except Exception as e:
            logger.error(f"Error inserting PDF report: {e}")
            return -1
    
    def get_pdf_reports_by_user(self, user_id: Optional[int] = None, limit: int = 50) -> List[Dict]:
        """
        Get PDF reports for a user (or all if user_id is None)
        
        Returns:
            List of report dictionaries
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            if user_id:
                cursor.execute('''
                    SELECT pr.*, d.original_filename, d.created_at as detection_date
                    FROM pdf_reports pr
                    LEFT JOIN detections d ON pr.detection_id = d.id
                    WHERE pr.user_id = %s AND pr.is_active = TRUE
                    ORDER BY pr.created_at DESC
                    LIMIT %s
                ''', (user_id, limit))
            else:
                cursor.execute('''
                    SELECT pr.*, d.original_filename, d.created_at as detection_date
                    FROM pdf_reports pr
                    LEFT JOIN detections d ON pr.detection_id = d.id
                    WHERE pr.is_active = TRUE
                    ORDER BY pr.created_at DESC
                    LIMIT %s
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error retrieving PDF reports: {e}")
            return []
    
    def get_pdf_report_by_id(self, report_id: int) -> Optional[Dict]:
        """
        Get a specific PDF report by ID
        
        Returns:
            Report dictionary or None if not found
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute('''
                SELECT pr.*, d.original_filename, d.created_at as detection_date
                FROM pdf_reports pr
                LEFT JOIN detections d ON pr.detection_id = d.id
                WHERE pr.id = %s AND pr.is_active = TRUE
            ''', (report_id,))
            
            result = cursor.fetchone()
            conn.close()
            return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error retrieving PDF report: {e}")
            return None
    
    # ============================================
    # ⚙️ SITE SETTINGS METHODS
    # ============================================
    
    def get_site_settings(self):
        """Récupérer tous les paramètres du site depuis la base (PostgreSQL)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Créer la table si elle n'existe pas (PostgreSQL syntax)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS site_settings (
                    id SERIAL PRIMARY KEY,
                    key VARCHAR(255) UNIQUE NOT NULL,
                    value TEXT,
                    category VARCHAR(100),
                    data_type VARCHAR(20) DEFAULT 'string',
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Vérifier si la table est vide
            cursor.execute('SELECT COUNT(*) FROM site_settings')
            count = cursor.fetchone()[0]
            
            if count == 0:
                # Insérer les valeurs par défaut
                default_settings = [
                    ('enable_chatbot', 'true', 'features', 'boolean', 'Activer/désactiver le chatbot'),
                    ('enable_detection', 'true', 'features', 'boolean', 'Activer/désactiver la détection d''images'),
                    ('enable_history', 'true', 'features', 'boolean', 'Activer l''historique'),
                    ('enable_registration', 'true', 'features', 'boolean', 'Autoriser les inscriptions'),
                    ('enable_email_verification', 'false', 'features', 'boolean', 'Vérification email'),
                    ('enable_two_factor', 'false', 'features', 'boolean', 'Authentification à 2 facteurs'),
                    ('max_detections_per_day', '50', 'limits', 'integer', 'Détections max par jour par utilisateur'),
                    ('max_chat_messages_per_day', '100', 'limits', 'integer', 'Messages chatbot max par jour'),
                    ('max_file_size_mb', '10', 'limits', 'integer', 'Taille max fichier (MB)'),
                    ('session_timeout_minutes', '60', 'limits', 'integer', 'Timeout session (minutes)'),
                    ('min_password_length', '8', 'security', 'integer', 'Longueur min mot de passe'),
                    ('require_special_chars', 'true', 'security', 'boolean', 'Caractères spéciaux requis'),
                    ('max_login_attempts', '5', 'security', 'integer', 'Tentatives de connexion max'),
                    ('lockout_duration_minutes', '30', 'security', 'integer', 'Durée de blocage (minutes)'),
                    ('site_name', 'Car Recognition AI', 'general', 'string', 'Nom du site'),
                    ('default_language', 'Français', 'general', 'string', 'Langue par défaut'),
                    ('contact_email', 'contact@carrecognition.com', 'general', 'string', 'Email de contact'),
                    ('support_email', 'support@carrecognition.com', 'general', 'string', 'Email support'),
                    ('timezone', 'Europe/Paris', 'general', 'string', 'Fuseau horaire')
                ]
                
                # Insertion en une seule requête
                cursor.executemany('''
                    INSERT INTO site_settings (key, value, category, data_type, description)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (key) DO NOTHING
                ''', default_settings)
                conn.commit()
            
            # Récupérer tous les paramètres
            cursor.execute('SELECT key, value, data_type FROM site_settings')
            rows = cursor.fetchall()
            
            # Convertir les valeurs selon leur type
            settings = {}
            for key, value, data_type in rows:
                if data_type == 'boolean':
                    settings[key] = value.lower() in ('true', '1', 'yes', 'on', 't')
                elif data_type == 'integer':
                    try:
                        settings[key] = int(value) if value else 0
                    except:
                        settings[key] = 0
                elif data_type == 'float':
                    try:
                        settings[key] = float(value) if value else 0.0
                    except:
                        settings[key] = 0.0
                else:
                    settings[key] = value
            
            return settings
            
        except Exception as e:
            logger.error(f"Erreur chargement paramètres PostgreSQL: {e}")
            conn.rollback()
            return self._get_default_settings()
        finally:
            conn.close()
    
    def update_site_setting(self, key, value):
        """Mettre à jour un paramètre (PostgreSQL)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Convertir la valeur en string pour stockage
            if isinstance(value, bool):
                value_str = 'true' if value else 'false'
            else:
                value_str = str(value)
            
            # UPSERT avec PostgreSQL syntax
            cursor.execute('''
                INSERT INTO site_settings (key, value, updated_at)
                VALUES (%s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (key) DO UPDATE 
                SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at
            ''', (key, value_str))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Erreur mise à jour paramètre: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def _get_default_settings(self):
        """Paramètres par défaut"""
        return {
            'enable_chatbot': True,
            'enable_detection': True,
            'enable_history': True,
            'enable_registration': True,
            'enable_email_verification': False,
            'enable_two_factor': False,
            'max_detections_per_day': 50,
            'max_chat_messages_per_day': 100,
            'max_file_size_mb': 10,
            'session_timeout_minutes': 60,
            'min_password_length': 8,
            'require_special_chars': True,
            'max_login_attempts': 5,
            'lockout_duration_minutes': 30,
            'site_name': 'Car Recognition AI',
            'default_language': 'Français',
            'contact_email': 'contact@carrecognition.com',
            'support_email': 'support@carrecognition.com',
            'timezone': 'Europe/Paris'
        }

    def insert_pdf_report(self, detection_id: int, report_filename: str, 
                         report_path: Optional[str] = None, file_size: Optional[int] = None,
                         num_cars_detected: int = 0, language: str = "fr",
                         report_summary: Optional[str] = None,
                         user_id: Optional[int] = None) -> int:
        """
        Insert a PDF report record into PostgreSQL
        
        Returns:
            Report ID if successful, -1 otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO pdf_reports 
                (user_id, detection_id, report_filename, report_path, file_size,
                 num_cars_detected, language, report_summary)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            ''', (
                user_id,
                detection_id,
                report_filename,
                report_path,
                file_size,
                num_cars_detected,
                language,
                report_summary
            ))
            
            report_id = cursor.fetchone()[0]
            conn.commit()
            conn.close()
            return report_id
        except Exception as e:
            logger.error(f"Error inserting PDF report: {e}")
            return -1
    
    def get_pdf_reports_by_user(self, user_id: Optional[int] = None, limit: int = 50) -> List[Dict]:
        """
        Get PDF reports for a user (or all if user_id is None)
        
        Returns:
            List of report dictionaries
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            if user_id:
                cursor.execute('''
                    SELECT pr.*, d.original_filename, d.created_at as detection_date
                    FROM pdf_reports pr
                    LEFT JOIN detections d ON pr.detection_id = d.id
                    WHERE pr.user_id = %s AND pr.is_active = TRUE
                    ORDER BY pr.created_at DESC
                    LIMIT %s
                ''', (user_id, limit))
            else:
                cursor.execute('''
                    SELECT pr.*, d.original_filename, d.created_at as detection_date
                    FROM pdf_reports pr
                    LEFT JOIN detections d ON pr.detection_id = d.id
                    WHERE pr.is_active = TRUE
                    ORDER BY pr.created_at DESC
                    LIMIT %s
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error retrieving PDF reports: {e}")
            return []
    
    def get_pdf_report_by_id(self, report_id: int) -> Optional[Dict]:
        """
        Get a specific PDF report by ID
        
        Returns:
            Report dictionary or None if not found
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute('''
                SELECT pr.*, d.original_filename, d.created_at as detection_date
                FROM pdf_reports pr
                LEFT JOIN detections d ON pr.detection_id = d.id
                WHERE pr.id = %s AND pr.is_active = TRUE
            ''', (report_id,))
            
            result = cursor.fetchone()
            conn.close()
            return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error retrieving PDF report: {e}")
            return None
    
    # ============================================
    # ⚙️ SITE SETTINGS METHODS
    # ============================================
    
    def get_site_settings(self):
        """Récupérer tous les paramètres du site depuis la base (PostgreSQL)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Créer la table si elle n'existe pas (PostgreSQL syntax)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS site_settings (
                    id SERIAL PRIMARY KEY,
                    key VARCHAR(255) UNIQUE NOT NULL,
                    value TEXT,
                    category VARCHAR(100),
                    data_type VARCHAR(20) DEFAULT 'string',
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Vérifier si la table est vide
            cursor.execute('SELECT COUNT(*) FROM site_settings')
            count = cursor.fetchone()[0]
            
            if count == 0:
                # Insérer les valeurs par défaut
                default_settings = [
                    ('enable_chatbot', 'true', 'features', 'boolean', 'Activer/désactiver le chatbot'),
                    ('enable_detection', 'true', 'features', 'boolean', 'Activer/désactiver la détection d''images'),
                    ('enable_history', 'true', 'features', 'boolean', 'Activer l''historique'),
                    ('enable_registration', 'true', 'features', 'boolean', 'Autoriser les inscriptions'),
                    ('enable_email_verification', 'false', 'features', 'boolean', 'Vérification email'),
                    ('enable_two_factor', 'false', 'features', 'boolean', 'Authentification à 2 facteurs'),
                    ('max_detections_per_day', '50', 'limits', 'integer', 'Détections max par jour par utilisateur'),
                    ('max_chat_messages_per_day', '100', 'limits', 'integer', 'Messages chatbot max par jour'),
                    ('max_file_size_mb', '10', 'limits', 'integer', 'Taille max fichier (MB)'),
                    ('session_timeout_minutes', '60', 'limits', 'integer', 'Timeout session (minutes)'),
                    ('min_password_length', '8', 'security', 'integer', 'Longueur min mot de passe'),
                    ('require_special_chars', 'true', 'security', 'boolean', 'Caractères spéciaux requis'),
                    ('max_login_attempts', '5', 'security', 'integer', 'Tentatives de connexion max'),
                    ('lockout_duration_minutes', '30', 'security', 'integer', 'Durée de blocage (minutes)'),
                    ('site_name', 'Car Recognition AI', 'general', 'string', 'Nom du site'),
                    ('default_language', 'Français', 'general', 'string', 'Langue par défaut'),
                    ('contact_email', 'contact@carrecognition.com', 'general', 'string', 'Email de contact'),
                    ('support_email', 'support@carrecognition.com', 'general', 'string', 'Email support'),
                    ('timezone', 'Europe/Paris', 'general', 'string', 'Fuseau horaire')
                ]
                
                # Insertion en une seule requête
                cursor.executemany('''
                    INSERT INTO site_settings (key, value, category, data_type, description)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (key) DO NOTHING
                ''', default_settings)
                conn.commit()
            
            # Récupérer tous les paramètres
            cursor.execute('SELECT key, value, data_type FROM site_settings')
            rows = cursor.fetchall()
            
            # Convertir les valeurs selon leur type
            settings = {}
            for key, value, data_type in rows:
                if data_type == 'boolean':
                    settings[key] = value.lower() in ('true', '1', 'yes', 'on', 't')
                elif data_type == 'integer':
                    try:
                        settings[key] = int(value) if value else 0
                    except:
                        settings[key] = 0
                elif data_type == 'float':
                    try:
                        settings[key] = float(value) if value else 0.0
                    except:
                        settings[key] = 0.0
                else:
                    settings[key] = value
            
            return settings
            
        except Exception as e:
            logger.error(f"Erreur chargement paramètres PostgreSQL: {e}")
            conn.rollback()
            return self._get_default_settings()
        finally:
            conn.close()
    
    def update_site_setting(self, key, value):
        """Mettre à jour un paramètre (PostgreSQL)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Convertir la valeur en string pour stockage
            if isinstance(value, bool):
                value_str = 'true' if value else 'false'
            else:
                value_str = str(value)
            
            # UPSERT avec PostgreSQL syntax
            cursor.execute('''
                INSERT INTO site_settings (key, value, updated_at)
                VALUES (%s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (key) DO UPDATE 
                SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at
            ''', (key, value_str))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Erreur mise à jour paramètre: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def _get_default_settings(self):
        """Paramètres par défaut"""
        return {
            'enable_chatbot': True,
            'enable_detection': True,
            'enable_history': True,
            'enable_registration': True,
            'enable_email_verification': False,
            'enable_two_factor': False,
            'max_detections_per_day': 50,
            'max_chat_messages_per_day': 100,
            'max_file_size_mb': 10,
            'session_timeout_minutes': 60,
            'min_password_length': 8,
            'require_special_chars': True,
            'max_login_attempts': 5,
            'lockout_duration_minutes': 30,
            'site_name': 'Car Recognition AI',
            'default_language': 'Français',
            'contact_email': 'contact@carrecognition.com',
            'support_email': 'support@carrecognition.com',
            'timezone': 'Europe/Paris'
        }

    def insert_pdf_report(self, detection_id: int, report_filename: str, 
                         report_path: Optional[str] = None, file_size: Optional[int] = None,
                         num_cars_detected: int = 0, language: str = "fr",
                         report_summary: Optional[str] = None,
                         user_id: Optional[int] = None) -> int:
        """
        Insert a PDF report record into PostgreSQL
        
        Returns:
            Report ID if successful, -1 otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO pdf_reports 
                (user_id, detection_id, report_filename, report_path, file_size,
                 num_cars_detected, language, report_summary)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            ''', (
                user_id,
                detection_id,
                report_filename,
                report_path,
                file_size,
                num_cars_detected,
                language,
                report_summary
            ))
            
            report_id = cursor.fetchone()[0]
            conn.commit()
            conn.close()
            return report_id
        except Exception as e:
            logger.error(f"Error inserting PDF report: {e}")
            return -1
    
    def get_pdf_reports_by_user(self, user_id: Optional[int] = None, limit: int = 50) -> List[Dict]:
        """
        Get PDF reports for a user (or all if user_id is None)
        
        Returns:
            List of report dictionaries
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            if user_id:
                cursor.execute('''
                    SELECT pr.*, d.original_filename, d.created_at as detection_date
                    FROM pdf_reports pr
                    LEFT JOIN detections d ON pr.detection_id = d.id
                    WHERE pr.user_id = %s AND pr.is_active = TRUE
                    ORDER BY pr.created_at DESC
                    LIMIT %s
                ''', (user_id, limit))
            else:
                cursor.execute('''
                    SELECT pr.*, d.original_filename, d.created_at as detection_date
                    FROM pdf_reports pr
                    LEFT JOIN detections d ON pr.detection_id = d.id
                    WHERE pr.is_active = TRUE
                    ORDER BY pr.created_at DESC
                    LIMIT %s
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error retrieving PDF reports: {e}")
            return []
    
    def get_pdf_report_by_id(self, report_id: int) -> Optional[Dict]:
        """
        Get a specific PDF report by ID
        
        Returns:
            Report dictionary or None if not found
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute('''
                SELECT pr.*, d.original_filename, d.created_at as detection_date
                FROM pdf_reports pr
                LEFT JOIN detections d ON pr.detection_id = d.id
                WHERE pr.id = %s AND pr.is_active = TRUE
            ''', (report_id,))
            
            result = cursor.fetchone()
            conn.close()
            return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error retrieving PDF report: {e}")
            return None
    
    # ============================================
    # ⚙️ SITE SETTINGS METHODS
    # ============================================
    
    def get_site_settings(self):
        """Récupérer tous les paramètres du site depuis la base (PostgreSQL)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Créer la table si elle n'existe pas (PostgreSQL syntax)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS site_settings (
                    id SERIAL PRIMARY KEY,
                    key VARCHAR(255) UNIQUE NOT NULL,
                    value TEXT,
                    category VARCHAR(100),
                    data_type VARCHAR(20) DEFAULT 'string',
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Vérifier si la table est vide
            cursor.execute('SELECT COUNT(*) FROM site_settings')
            count = cursor.fetchone()[0]
            
            if count == 0:
                # Insérer les valeurs par défaut
                default_settings = [
                    ('enable_chatbot', 'true', 'features', 'boolean', 'Activer/désactiver le chatbot'),
                    ('enable_detection', 'true', 'features', 'boolean', 'Activer/désactiver la détection d''images'),
                    ('enable_history', 'true', 'features', 'boolean', 'Activer l''historique'),
                    ('enable_registration', 'true', 'features', 'boolean', 'Autoriser les inscriptions'),
                    ('enable_email_verification', 'false', 'features', 'boolean', 'Vérification email'),
                    ('enable_two_factor', 'false', 'features', 'boolean', 'Authentification à 2 facteurs'),
                    ('max_detections_per_day', '50', 'limits', 'integer', 'Détections max par jour par utilisateur'),
                    ('max_chat_messages_per_day', '100', 'limits', 'integer', 'Messages chatbot max par jour'),
                    ('max_file_size_mb', '10', 'limits', 'integer', 'Taille max fichier (MB)'),
                    ('session_timeout_minutes', '60', 'limits', 'integer', 'Timeout session (minutes)'),
                    ('min_password_length', '8', 'security', 'integer', 'Longueur min mot de passe'),
                    ('require_special_chars', 'true', 'security', 'boolean', 'Caractères spéciaux requis'),
                    ('max_login_attempts', '5', 'security', 'integer', 'Tentatives de connexion max'),
                    ('lockout_duration_minutes', '30', 'security', 'integer', 'Durée de blocage (minutes)'),
                    ('site_name', 'Car Recognition AI', 'general', 'string', 'Nom du site'),
                    ('default_language', 'Français', 'general', 'string', 'Langue par défaut'),
                    ('contact_email', 'contact@carrecognition.com', 'general', 'string', 'Email de contact'),
                    ('support_email', 'support@carrecognition.com', 'general', 'string', 'Email support'),
                    ('timezone', 'Europe/Paris', 'general', 'string', 'Fuseau horaire')
                ]
                
                # Insertion en une seule requête
                cursor.executemany('''
                    INSERT INTO site_settings (key, value, category, data_type, description)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (key) DO NOTHING
                ''', default_settings)
                conn.commit()
            
            # Récupérer tous les paramètres
            cursor.execute('SELECT key, value, data_type FROM site_settings')
            rows = cursor.fetchall()
            
            # Convertir les valeurs selon leur type
            settings = {}
            for key, value, data_type in rows:
                if data_type == 'boolean':
                    settings[key] = value.lower() in ('true', '1', 'yes', 'on', 't')
                elif data_type == 'integer':
                    try:
                        settings[key] = int(value) if value else 0
                    except:
                        settings[key] = 0
                elif data_type == 'float':
                    try:
                        settings[key] = float(value) if value else 0.0
                    except:
                        settings[key] = 0.0
                else:
                    settings[key] = value
            
            return settings
            
        except Exception as e:
            logger.error(f"Erreur chargement paramètres PostgreSQL: {e}")
            conn.rollback()
            return self._get_default_settings()
        finally:
            conn.close()
    
    def update_site_setting(self, key, value):
        """Mettre à jour un paramètre (PostgreSQL)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Convertir la valeur en string pour stockage
            if isinstance(value, bool):
                value_str = 'true' if value else 'false'
            else:
                value_str = str(value)
            
            # UPSERT avec PostgreSQL syntax
            cursor.execute('''
                INSERT INTO site_settings (key, value, updated_at)
                VALUES (%s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (key) DO UPDATE 
                SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at
            ''', (key, value_str))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Erreur mise à jour paramètre: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def _get_default_settings(self):
        """Paramètres par défaut"""
        return {
            'enable_chatbot': True,
            'enable_detection': True,
            'enable_history': True,
            'enable_registration': True,
            'enable_email_verification': False,
            'enable_two_factor': False,
            'max_detections_per_day': 50,
            'max_chat_messages_per_day': 100,
            'max_file_size_mb': 10,
            'session_timeout_minutes': 60,
            'min_password_length': 8,
            'require_special_chars': True,
            'max_login_attempts': 5,
            'lockout_duration_minutes': 30,
            'site_name': 'Car Recognition AI',
            'default_language': 'Français',
            'contact_email': 'contact@carrecognition.com',
            'support_email': 'support@carrecognition.com',
            'timezone': 'Europe/Paris'
        }
    
    def get_all_detections(self, limit: int = 1000, user_id: Optional[int] = None, 
                          start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Récupère toutes les détections avec filtres"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            query = """
                SELECT 
                    d.*,
                    u.username,
                    u.email,
                    u.is_admin,
                    dd.predicted_brand,
                    dd.predicted_model,
                    dd.bbox_confidence,
                    dd.brand_confidence,
                    dd.model_confidence
                FROM detections d
                LEFT JOIN users u ON d.user_id = u.id
                LEFT JOIN detection_details dd ON d.id = dd.detection_id
                WHERE 1=1
            """
            params = []
            
            if user_id:
                query += " AND d.user_id = %s"
                params.append(user_id)
            
            if start_date:
                query += " AND DATE(d.created_at) >= %s"
                params.append(start_date)
            
            if end_date:
                query += " AND DATE(d.created_at) <= %s"
                params.append(end_date)
            
            query += " ORDER BY d.created_at DESC LIMIT %s"
            params.append(limit)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Erreur get_all_detections: {e}")
            return []
    
    def get_all_chats(self, limit: int = 1000, user_id: Optional[int] = None,
                     start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Récupère tous les chats avec filtres"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            query = """
                SELECT 
                    ch.*,
                    u.username,
                    u.email,
                    u.is_admin
                FROM chat_history ch
                LEFT JOIN users u ON ch.user_id = u.id
                WHERE 1=1
            """
            params = []
            
            if user_id:
                query += " AND ch.user_id = %s"
                params.append(user_id)
            
            if start_date:
                query += " AND DATE(ch.created_at) >= %s"
                params.append(start_date)
            
            if end_date:
                query += " AND DATE(ch.created_at) <= %s"
                params.append(end_date)
            
            query += " ORDER BY ch.created_at DESC LIMIT %s"
            params.append(limit)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Erreur get_all_chats: {e}")
            return []


# ============================================
# 📊 ANALYTICS MANAGER
# ============================================

class AnalyticsManager:
    """Handles analytics queries for dashboard"""
    
    def __init__(self, get_connection_func):
        self._get_connection = get_connection_func
    
    def get_kpi_metrics(self):
        """Get overall KPI metrics for top cards"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT
                    COUNT(DISTINCT d.id) as total_detections,
                    COUNT(DISTINCT d.user_id) as total_users,
                    COUNT(DISTINCT dd.brand_id) as unique_brands,
                    COUNT(DISTINCT dd.model_id) as unique_models,
                    ROUND(AVG(d.avg_confidence)::NUMERIC, 3) as avg_confidence,
                    ROUND(AVG(d.processing_time)::NUMERIC, 3) as avg_processing_time,
                    MAX(d.processing_time) as max_processing_time
                FROM detections d
                LEFT JOIN detection_details dd ON d.id = dd.detection_id
            """)
            
            result = cursor.fetchone()
            conn.close()
            return dict(result) if result else {}
        except Exception as e:
            logger.error(f"Error getting KPI metrics: {e}")
            return {}
    
    def get_daily_stats(self, days=30):
        """Get daily detection and chat statistics for line chart"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                WITH date_range AS (
                    SELECT DATE(NOW() - INTERVAL '1 day' * generate_series(0, %s)) as date
                ),
                daily_detections AS (
                    SELECT DATE(d.created_at) as date, COUNT(*) as detection_count
                    FROM detections d
                    GROUP BY DATE(d.created_at)
                ),
                daily_chats AS (
                    SELECT DATE(ch.created_at) as date, COUNT(*) as chat_count
                    FROM chat_history ch
                    GROUP BY DATE(ch.created_at)
                )
                SELECT 
                    dr.date,
                    COALESCE(dd.detection_count, 0) as detections,
                    COALESCE(dc.chat_count, 0) as chats
                FROM date_range dr
                LEFT JOIN daily_detections dd ON dr.date = dd.date
                LEFT JOIN daily_chats dc ON dr.date = dc.date
                ORDER BY dr.date
            """, (days,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting daily stats: {e}")
            return []
    
    def get_brand_distribution(self, limit=10):
        """Get top brands detected"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    cb.name as brand_name,
                    COUNT(*) as detection_count,
                    ROUND(AVG(dd.brand_confidence)::NUMERIC, 3) as avg_confidence
                FROM detection_details dd
                JOIN car_brands cb ON dd.brand_id = cb.id
                GROUP BY cb.name
                ORDER BY detection_count DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting brand distribution: {e}")
            return []
    
    def get_model_distribution(self, limit=10):
        """Get top models detected"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    cm.name as model_name,
                    cb.name as brand_name,
                    COUNT(*) as detection_count,
                    ROUND(AVG(dd.model_confidence)::NUMERIC, 3) as avg_confidence
                FROM detection_details dd
                JOIN car_models cm ON dd.model_id = cm.id
                JOIN car_brands cb ON cm.brand_id = cb.id
                GROUP BY cm.name, cb.name
                ORDER BY detection_count DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting model distribution: {e}")
            return []
    
    def get_confidence_distribution(self):
        """Get distribution of confidence scores"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    confidence_range,
                    COUNT(*) as count
                FROM (
                    SELECT 
                        CASE 
                            WHEN dd.bbox_confidence >= 0.9 THEN '90-100%'
                            WHEN dd.bbox_confidence >= 0.8 THEN '80-90%'
                            WHEN dd.bbox_confidence >= 0.7 THEN '70-80%'
                            WHEN dd.bbox_confidence >= 0.6 THEN '60-70%'
                            ELSE 'Below 60%'
                        END as confidence_range,
                        CASE 
                            WHEN dd.bbox_confidence >= 0.9 THEN 1
                            WHEN dd.bbox_confidence >= 0.8 THEN 2
                            WHEN dd.bbox_confidence >= 0.7 THEN 3
                            WHEN dd.bbox_confidence >= 0.6 THEN 4
                            ELSE 5
                        END as sort_order
                    FROM detection_details dd
                ) subquery
                GROUP BY confidence_range, sort_order
                ORDER BY sort_order
            """)
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting confidence distribution: {e}")
            return []
    
    def get_chat_stats(self):
        """Get overall chat statistics"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_messages,
                    COUNT(DISTINCT session_id) as total_sessions,
                    COUNT(DISTINCT user_id) as users_who_chatted,
                    ROUND(AVG(response_time)::NUMERIC, 3) as avg_response_time,
                    ROUND(AVG(COALESCE(confidence_score, 0))::NUMERIC, 3) as avg_intent_confidence
                FROM chat_history
            """)
            
            result = cursor.fetchone()
            conn.close()
            return dict(result) if result else {}
        except Exception as e:
            logger.error(f"Error getting chat stats: {e}")
            return {}
    
    def get_top_intents(self, limit=5):
        """Get most detected intents"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    detected_intent,
                    COUNT(*) as count,
                    ROUND(AVG(COALESCE(confidence_score, 0))::NUMERIC, 3) as avg_confidence
                FROM chat_history
                WHERE detected_intent IS NOT NULL
                GROUP BY detected_intent
                ORDER BY count DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting top intents: {e}")
            return []
    
    def get_top_users(self, limit=10):
        """Get most active users"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    u.username,
                    u.email,
                    COUNT(DISTINCT d.id) as detections,
                    COUNT(DISTINCT ch.id) as messages,
                    MAX(GREATEST(COALESCE(d.created_at, '1970-01-01'), COALESCE(ch.created_at, '1970-01-01'))) as last_activity
                FROM users u
                LEFT JOIN detections d ON u.id = d.user_id
                LEFT JOIN chat_history ch ON u.id = ch.user_id
                GROUP BY u.id, u.username, u.email
                HAVING COUNT(DISTINCT d.id) > 0 OR COUNT(DISTINCT ch.id) > 0
                ORDER BY (COUNT(DISTINCT d.id) + COUNT(DISTINCT ch.id)) DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting top users: {e}")
            return []
    
    def get_user_activity_by_hour(self):
        """Get activity distribution by hour of day"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    EXTRACT(HOUR FROM d.created_at)::INT as hour,
                    COUNT(*) as activity_count
                FROM detections d
                GROUP BY EXTRACT(HOUR FROM d.created_at)::INT
                ORDER BY hour
            """)
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting user activity by hour: {e}")
            return []
    
    def get_recent_detections(self, limit=10):
        """Get recent detections with details"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    d.id,
                    u.username,
                    cb.name as brand,
                    cm.name as model,
                    dd.bbox_confidence as confidence,
                    d.created_at,
                    d.processing_time
                FROM detections d
                LEFT JOIN users u ON d.user_id = u.id
                LEFT JOIN detection_details dd ON d.id = dd.detection_id
                LEFT JOIN car_brands cb ON dd.brand_id = cb.id
                LEFT JOIN car_models cm ON dd.model_id = cm.id
                ORDER BY d.created_at DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting recent detections: {e}")
            return []
    
    def get_recent_chats(self, limit=10):
        """Get recent chat messages"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    ch.id,
                    u.username,
                    ch.user_message,
                    ch.detected_intent,
                    ch.created_at
                FROM chat_history ch
                LEFT JOIN users u ON ch.user_id = u.id
                ORDER BY ch.created_at DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting recent chats: {e}")
            return []
