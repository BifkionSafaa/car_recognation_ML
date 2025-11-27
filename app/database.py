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
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, processed_filename, predicted_brand, predicted_model,
                       bbox_confidence, created_at
                FROM detection_details
                ORDER BY created_at DESC
                LIMIT %s
            """, (limit,))

            rows = cursor.fetchall()
            conn.close()
            return rows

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
