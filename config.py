import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-super-secret-key-change-in-production')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    DATABASE = os.environ.get('DATABASE_URL', 'chatapp.db')
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')
