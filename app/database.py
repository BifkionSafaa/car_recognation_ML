"""
Database management for the Car Recognition system
"""
import sqlite3
from pathlib import Path
from typing import List, Tuple, Optional, Dict
from src.config import DATABASE_TYPE, SQLITE_DB_PATH
from src.logger import setup_logger

logger = setup_logger(__name__)

class DatabaseManager:
    """Manage SQLite database operations"""
    
    def __init__(self, db_path: Path = SQLITE_DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def init_database(self) -> None:
        """Initialize database with required tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Detections table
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
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def insert_detection(self, image_name: str, brand: str, model: str, confidence: float) -> int:
        """Insert a car detection record"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO detections (image_name, brand, model, confidence) VALUES (?, ?, ?, ?)',
                (image_name, brand, model, confidence)
            )
            conn.commit()
            detection_id = cursor.lastrowid
            conn.close()
            return detection_id
        except Exception as e:
            logger.error(f"Error inserting detection: {e}")
            return -1
    
    def insert_chat(self, user_message: str, bot_response: str, intent: str = None) -> None:
        """Insert a chat message"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO chat_history (user_message, bot_response, intent) VALUES (?, ?, ?)',
                (user_message, bot_response, intent)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error inserting chat: {e}")
    
    def get_detection_history(self, limit: int = 50) -> List[Tuple]:
        """Get detection history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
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
    
    def get_chat_history(self, limit: int = 50) -> List[Tuple]:
        """Get chat history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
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
