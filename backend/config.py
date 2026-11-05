import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
load_dotenv(os.path.join(BASE_DIR, '.env'))

class Config:
    BASE_DIR = BASE_DIR
    SECRET_KEY = os.getenv('SECRET_KEY', 'plantiq-secret-key-2026-jazan-it-grad')
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'plantiq_user')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'plantiq_pass123')
    DB_NAME = os.getenv('DB_NAME', 'plantiq_db')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    
    JWT_EXPIRATION_HOURS = 24

    # Resend Email Configuration
    RESEND_API_KEY = os.getenv('RESEND_API_KEY', '')
    SMTP_FROM = os.getenv('SMTP_FROM', 'PLANTIQ <notifications@cancv.com>')
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.resend.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 465))
    SMTP_USER = os.getenv('SMTP_USER', 'resend')
    SMTP_PASS = os.getenv('SMTP_PASS', '')

    # Google Gemini AI Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_API_BACKUP_KEY = os.getenv('GEMINI_API_BACKUP_KEY', '')
    GEMINI_API_KEY_3 = os.getenv('GEMINI_API_KEY_3', '')
    GEMINI_API_KEY_4 = os.getenv('GEMINI_API_KEY_4', '')
    GEMINI_API_KEY_5 = os.getenv('GEMINI_API_KEY_5', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.8-flash')

    @classmethod
    def get_gemini_keys(cls):
        """Returns all configured Gemini keys in priority order for fallback resilience."""
        raw_keys = [
            cls.GEMINI_API_KEY,
            cls.GEMINI_API_BACKUP_KEY,
            cls.GEMINI_API_KEY_3,
            cls.GEMINI_API_KEY_4,
            cls.GEMINI_API_KEY_5
        ]
        return [k for k in raw_keys if k and k.strip()]


