"""
Database management for the Car Recognition system
Uses PostgreSQL exclusively
"""
from typing import List, Tuple, Optional, Dict, Any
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
