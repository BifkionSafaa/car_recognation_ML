import hashlib
import secrets
import psycopg2
import uuid
from psycopg2.extras import RealDictCursor
import os
import json

POSTGRES_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': int(os.getenv('POSTGRES_PORT', 5432)),
    'database': os.getenv('POSTGRES_DB', 'car_recognition'),
    'user': os.getenv('POSTGRES_USER', 'postgres'),
    'password': os.getenv('POSTGRES_PASSWORD', 'postgre')
}

class DatabaseManager:                                                                                  
    """Handles user authentication, chat + detection history"""

    def _get_connection(self):
        return psycopg2.connect(**POSTGRES_CONFIG)

    # -----------------------------
    # PASSWORD HASHING
    # -----------------------------
    def _hash_password(self, password: str) -> str:
        salt = secrets.token_hex(16)
        pwd_hash = hashlib.sha256((salt + password).encode()).hexdigest()
        return f"{salt}|{pwd_hash}"

    def _verify_password(self, password: str, stored_hash: str) -> bool:
        try:
            salt, pwd_hash = stored_hash.split("|")
            new_hash = hashlib.sha256((salt + password).encode()).hexdigest()
            return new_hash == pwd_hash
        except:
            return False

    # -----------------------------
    # USER MANAGEMENT
    # -----------------------------
    def email_exists(self, email: str) -> bool:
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
        try:
            if self.email_exists(email):
                return None

            hashed_pwd = self._hash_password(password)

            name_parts = full_name.strip().split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""

            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            cursor.execute("""
                INSERT INTO users (username, email, password_hash, first_name, last_name)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, username, email
            """, (email.split("@")[0], email.lower(), hashed_pwd, first_name, last_name))

            user = cursor.fetchone()
            conn.commit()
            conn.close()

            return dict(user)

        except Exception as e:
            print("❌ Error creating user:", e)
            return None


    def authenticate_user(self, email: str, password: str):
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            cursor.execute("""
                SELECT id, username, email, password_hash, first_name, last_name
                FROM users
                WHERE LOWER(email)=LOWER(%s)
            """, (email.lower(),))

            user = cursor.fetchone()
            conn.close()

            if not user:
                return None

            if not self._verify_password(password, user["password_hash"]):
                return None

            return {
                "id": user["id"],
                "email": user["email"],
                "username": user["username"],
                "first_name": user["first_name"],
                "last_name": user["last_name"]
            }

        except Exception as e:
            print("❌ Error authenticating:", e)
            return None

    # -----------------------------
    # CHAT HISTORY
    # -----------------------------
    def insert_chat(self, user_id, user_message, bot_response,
                    detected_intent=None, detected_entities=None,
                    response_time=None, session_id=None):

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if session_id is None:
                session_id = str(uuid.uuid4())

            cursor.execute("""
                INSERT INTO chat_history (
                    user_id, session_id, user_message, user_message_tokens,
                    bot_response, bot_response_tokens, detected_intent,
                    detected_entities, response_time
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                user_id,
                session_id,
                user_message,
                len(user_message.split()),
                bot_response,
                len(bot_response.split()),
                detected_intent,
                json.dumps(detected_entities) if detected_entities else None,
                response_time
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            print("❌ Error inserting chat:", e)

    def get_chat_history(self, limit=100):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT user_message, bot_response, detected_intent, created_at
                FROM chat_history
                ORDER BY created_at DESC
                LIMIT %s
            """, (limit,))

            rows = cursor.fetchall()
            conn.close()
            return rows

        except Exception as e:
            print("❌ Error fetching chat history:", e)
            return []

    # -----------------------------
    # DETECTION HISTORY
    # -----------------------------
    def get_detection_history(self, limit=100):
     try:
        conn = self._get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT 
                d.id as detection_id,
                d.original_filename,
                d.processed_filename,
                dd.predicted_brand,
                dd.predicted_model,
                dd.bbox_confidence,
                d.created_at,
                u.username
            FROM detections d
            LEFT JOIN detection_details dd ON d.id = dd.detection_id
            LEFT JOIN users u ON d.user_id = u.id
            ORDER BY d.created_at DESC
            LIMIT %s
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
        
     except Exception as e:
        print("❌ Error fetching detection history:", e)
        return []
    
    def delete_detection(self, detection_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM detections WHERE id = %s", (detection_id,))
        conn.commit()
        conn.close()

    def delete_chat(self, chat_timestamp):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM chat_history WHERE created_at = %s", (chat_timestamp,))
        conn.commit()
        conn.close()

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
            print(f"Error getting KPI metrics: {e}")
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
            print(f"Error getting daily stats: {e}")
            return []
    
    # ===== DETECTION ANALYTICS =====
    
    def get_brand_distribution(self, limit=10):
        """Get top brands detected"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting brand distribution: {e}")
            return []
    
    def get_model_distribution(self, limit=10):
        """Get top models detected"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting model distribution: {e}")
            return []
    
    def get_confidence_distribution(self):
        """Get distribution of confidence scores"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    CASE 
                        WHEN dd.bbox_confidence >= 0.9 THEN '90-100%'
                        WHEN dd.bbox_confidence >= 0.8 THEN '80-90%'
                        WHEN dd.bbox_confidence >= 0.7 THEN '70-80%'
                        WHEN dd.bbox_confidence >= 0.6 THEN '60-70%'
                        ELSE 'Below 60%'
                    END as confidence_range,
                    COUNT(*) as count
                FROM detection_details dd
                GROUP BY confidence_range
                ORDER BY 
                    CASE confidence_range
                        WHEN '90-100%' THEN 1
                        WHEN '80-90%' THEN 2
                        WHEN '70-80%' THEN 3
                        WHEN '60-70%' THEN 4
                        ELSE 5
                    END
            """)
            
            results = cursor.fetchall()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Error getting confidence distribution: {e}")
            return []
    
    # ===== CHAT ANALYTICS =====
    
    def get_chat_stats(self):
        """Get overall chat statistics"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting chat stats: {e}")
            return {}
    
    def get_top_intents(self, limit=5):
        """Get most detected intents"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting top intents: {e}")
            return []
    
    # ===== USER ANALYTICS =====
    
    def get_top_users(self, limit=10):
        """Get most active users"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    u.username,
                    u.email,
                    COUNT(DISTINCT d.id) as detections,
                    COUNT(DISTINCT ch.id) as messages,
                    MAX(GREATEST(d.created_at, ch.created_at)) as last_activity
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
            print(f"Error getting top users: {e}")
            return []
    
    def get_user_activity_by_hour(self):
        """Get activity distribution by hour of day"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting user activity by hour: {e}")
            return []
    
    # ===== RECENT DATA =====
    
    def get_recent_detections(self, limit=10):
        """Get recent detections with details"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting recent detections: {e}")
            return []
    
    def get_recent_chats(self, limit=10):
        """Get recent chat messages"""
        try:
            conn = self.get_connection()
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
            print(f"Error getting recent chats: {e}")
            return []

