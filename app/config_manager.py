"""
Gestionnaire de configuration global
"""
from app.database import DatabaseManager

class ConfigManager:
    """Singleton pour gérer la configuration du site"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._init()
        return cls._instance
    
    def _init(self):
        """Initialiser le gestionnaire de configuration"""
        self.db_manager = DatabaseManager()
        self._settings = None
        self._load_settings()
    
    def _load_settings(self):
        """Charger les paramètres depuis la base"""
        try:
            self._settings = self.db_manager.get_site_settings()
        except Exception as e:
            print(f"Erreur chargement paramètres: {e}")
            self._settings = self._get_default_settings()
    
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
    
    def get(self, key, default=None):
        """Obtenir une valeur de paramètre"""
        if self._settings is None:
            self._load_settings()
        return self._settings.get(key, default)
    
    def set(self, key, value):
        """Définir une valeur de paramètre"""
        success = self.db_manager.update_site_setting(key, value)
        if success:
            self._settings[key] = value
        return success
    
    def is_feature_enabled(self, feature):
        """Vérifier si une fonctionnalité est activée"""
        return self.get(f'enable_{feature}', True)
    
    def get_detection_config(self):
        """Obtenir la configuration de détection"""
        return {
            'enabled': self.is_feature_enabled('detection'),
            'max_per_day': self.get('max_detections_per_day', 50),
            'max_file_size': self.get('max_file_size_mb', 10) * 1024 * 1024,  # en bytes
            'show_top5': True,
            'enable_pdf_export': True
        }
    
    def get_chat_config(self):
        """Obtenir la configuration du chat"""
        return {
            'enabled': self.is_feature_enabled('chatbot'),
            'max_messages_per_day': self.get('max_chat_messages_per_day', 100),
            'session_timeout': self.get('session_timeout_minutes', 60) * 60,  # en secondes
            'enable_image_analysis': True
        }

# Instance globale
config_manager = ConfigManager()