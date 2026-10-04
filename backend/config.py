import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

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
