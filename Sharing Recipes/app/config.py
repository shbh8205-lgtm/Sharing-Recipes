import os
from dotenv import load_dotenv

load_dotenv()

# נתיב מוחלט (לא יחסי!) לשורש הפרויקט - כדי שבסיס הנתונים תמיד יימצא
# באותו מקום, בלי קשר לתיקיית העבודה שממנה מריצים את השרת (app/main.py
# מול wsgi.py בשורש, למשל, גורמים ל-cwd שונה ולכן לנתיב יחסי שונה).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, 'data.db')


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', f'sqlite:///{DEFAULT_DB_PATH}')
    UPLOAD_ROOT = os.getenv('UPLOAD_ROOT')
    ADMIN_ID = os.getenv('ADMIN_ID')


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
