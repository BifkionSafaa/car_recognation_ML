"""
Database management for the Car Recognition system
Supports both SQLite and PostgreSQL
"""
import sqlite3
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
from src.config import DATABASE_TYPE, SQLITE_DB_PATH, POSTGRES_CONFIG
from src.logger import setup_logger

logger = setup_logger(__name__)

# Try to import psycopg2 for PostgreSQL
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False
    logger.warning("psycopg2 not installed. PostgreSQL support unavailable. Install with: pip install psycopg2-binary")

class DatabaseManager:
    """Manage database operations (SQLite or PostgreSQL)"""
    
    def __init__(self, db_path: Path = SQLITE_DB_PATH):
        self.db_type = DATABASE_TYPE
        self.db_path = db_path
        
        if self.db_type == "sqlite":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self.init_database()
        elif self.db_type == "postgresql":
            if not POSTGRES_AVAILABLE:
                logger.error("PostgreSQL requested but psycopg2 not available. Falling back to SQLite.")
                self.db_type = "sqlite"
                self.init_database()
            else:
                # PostgreSQL tables are created via SQL script, not here
                logger.info("Using PostgreSQL database. Make sure tables are created using scripts/create_postgres_database.sql")
        else:
            logger.warning(f"Unknown database type: {self.db_type}. Using SQLite.")
            self.db_type = "sqlite"
            self.init_database()
    
    def _get_connection(self):
        """Get database connection based on type"""
        if self.db_type == "sqlite":
            return sqlite3.connect(self.db_path)
        elif self.db_type == "postgresql" and POSTGRES_AVAILABLE:
            return psycopg2.connect(**POSTGRES_CONFIG)
        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")
    
    def init_database(self) -> None:
        """Initialize SQLite database with required tables (PostgreSQL uses external script)"""
        if self.db_type != "sqlite":
            return  # PostgreSQL tables created via SQL script
        
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Detections table (simplified for SQLite compatibility)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    image_name TEXT NOT NULL,
                    brand TEXT NOT NULL,
                    model TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Chat history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_message TEXT NOT NULL,
                    bot_response TEXT NOT NULL,
                    intent TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Analysis results table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analysis_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    detection_id INTEGER,
                    analysis_type TEXT,
                    result TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (detection_id) REFERENCES detections(id)
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("SQLite database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def insert_detection(self, image_name: str, brand: str, model: str, confidence: float, 
                        user_id: Optional[int] = None, processing_time: Optional[float] = None,
                        image_width: Optional[int] = None, image_height: Optional[int] = None) -> int:
        """
        Insert a car detection record
        Supports both SQLite (simple) and PostgreSQL (full schema)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if self.db_type == "postgresql":
                # PostgreSQL: use full schema
                cursor.execute('''
                    INSERT INTO detections 
                    (user_id, original_filename, processing_time, image_width, image_height, 
                     detection_count, avg_confidence, max_confidence) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                ''', (
                    user_id,
                    image_name,
                    processing_time or 0.0,
                    image_width,
                    image_height,
                    1,  # detection_count
                    confidence,  # avg_confidence
                    confidence   # max_confidence
                ))
                detection_id = cursor.fetchone()[0]
            else:
                # SQLite: use simple schema
                cursor.execute(
                    'INSERT INTO detections (image_name, brand, model, confidence) VALUES (?, ?, ?, ?)',
                    (image_name, brand, model, confidence)
                )
                detection_id = cursor.lastrowid
            
            conn.commit()
            conn.close()
            return detection_id
        except Exception as e:
            logger.error(f"Error inserting detection: {e}")
            return -1
    
    def insert_chat(self, user_message: str, bot_response: str, intent: str = None,
                    user_id: Optional[int] = None, session_id: Optional[str] = None) -> None:
        """Insert a chat message"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if self.db_type == "postgresql":
                # PostgreSQL: use full schema
                cursor.execute('''
                    INSERT INTO chat_history (user_id, session_id, user_message, bot_response, detected_intent)
                    VALUES (%s, %s, %s, %s, %s)
                ''', (user_id, session_id or 'default', user_message, bot_response, intent))
            else:
                # SQLite: use simple schema
                cursor.execute(
                    'INSERT INTO chat_history (user_message, bot_response, intent) VALUES (?, ?, ?)',
                    (user_message, bot_response, intent)
                )
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error inserting chat: {e}")
    
    def get_detection_history(self, limit: int = 50, user_id: Optional[int] = None) -> List[Tuple]:
        """Get detection history"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if self.db_type == "postgresql":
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
            else:
                # SQLite
                cursor.execute(
                    'SELECT id, image_name, brand, model, confidence, timestamp FROM detections ORDER BY timestamp DESC LIMIT ?',
                    (limit,)
                )
            
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Error retrieving detection history: {e}")
            return []
    
    def get_chat_history(self, limit: int = 50, user_id: Optional[int] = None) -> List[Tuple]:
        """Get chat history"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if self.db_type == "postgresql":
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
            else:
                # SQLite
                cursor.execute(
                    'SELECT user_message, bot_response, intent, timestamp FROM chat_history ORDER BY timestamp DESC LIMIT ?',
                    (limit,)
                )
            
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Error retrieving chat history: {e}")
            return []
