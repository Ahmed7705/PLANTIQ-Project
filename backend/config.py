import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
load_dotenv(os.path.join(BASE_DIR, '.env'))


def _env_int(name, default):
    value = os.getenv(name)
    return int(value) if value not in (None, '') else default


class Config:
    BASE_DIR = BASE_DIR
    SECRET_KEY = os.getenv('SECRET_KEY', 'plantiq-secret-key-2026-jazan-it-grad')

    # MySQL/MariaDB connection. Set these in Vercel Environment Variables
    # and in the local, git-ignored .env file. The TIDB_* aliases preserve
    # compatibility with the earlier TiDB setup option.
    DB_HOST = os.getenv('DB_HOST') or os.getenv('TIDB_HOST') or 'localhost'
    DB_USER = os.getenv('DB_USER') or os.getenv('TIDB_USER') or 'plantiq_user'
    DB_PASSWORD = os.getenv('DB_PASSWORD') or os.getenv('TIDB_PASSWORD') or ''
    DB_NAME = os.getenv('DB_NAME') or os.getenv('TIDB_DATABASE') or 'plantiq_db'
    DB_PORT = _env_int('DB_PORT', _env_int('TIDB_PORT', 3306))
    DB_CONNECT_TIMEOUT = _env_int('DB_CONNECT_TIMEOUT', 10)
    DB_READ_TIMEOUT = _env_int('DB_READ_TIMEOUT', 20)
    DB_WRITE_TIMEOUT = _env_int('DB_WRITE_TIMEOUT', 20)
    DB_SSL_CA = os.getenv('DB_SSL_CA', '').strip()

    UPLOAD_FOLDER = '/tmp/plantiq_uploads' if os.getenv('VERCEL') else os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

    JWT_EXPIRATION_HOURS = 24

    # Resend Email Configuration
    RESEND_API_KEY = os.getenv('RESEND_API_KEY', '')
    SMTP_FROM = os.getenv('SMTP_FROM', 'PLANTIQ <notifications@cancv.com>')
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.resend.com')
    SMTP_PORT = _env_int('SMTP_PORT', 465)
    SMTP_USER = os.getenv('SMTP_USER', 'resend')
    SMTP_PASS = os.getenv('SMTP_PASS') or os.getenv('RESEND_API_KEY', '')

    # Google Gemini AI Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_API_BACKUP_KEY = os.getenv('GEMINI_API_BACKUP_KEY', '')
    GEMINI_API_KEY_3 = os.getenv('GEMINI_API_KEY_3', '')
    GEMINI_API_KEY_4 = os.getenv('GEMINI_API_KEY_4', '')
    GEMINI_API_KEY_5 = os.getenv('GEMINI_API_KEY_5', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-flash-lite-latest')

    @classmethod
    def get_gemini_keys(cls):
        """Return configured Gemini keys in priority order."""
        raw_keys = [
            cls.GEMINI_API_KEY,
            cls.GEMINI_API_BACKUP_KEY,
            cls.GEMINI_API_KEY_3,
            cls.GEMINI_API_KEY_4,
            cls.GEMINI_API_KEY_5,
        ]
        return [key for key in raw_keys if key and key.strip()]
