import os

from flask import Flask, render_template
from flask_cors import CORS

from app.api.auth_routes import auth_bp
from app.api.recipe_routes import recipe_bp
from app.config import Config


def create_app(config_class=Config):
    # התמונות המעובדות (image_service.py) נשמרות תחת <שורש הפרויקט>/static,
    # לא תחת app/static (ברירת המחדל של Flask לפי מיקום החבילה app) - לכן
    # מצביעים את static_folder במפורש לשם, אחרת התמונות לא באמת נגישות ב-URL.
    # התמונות המעובדות (image_service.py) נשמרות תחת <שורש הפרויקט>/static,
    # לא תחת app/static (ברירת המחדל של Flask לפי מיקום חבילת app) - לכן
    # מצביעים את static_folder במפורש לשם, אחרת התמונות לא באמת נגישות ב-URL.
    _app_dir = os.path.dirname(os.path.abspath(__file__))
    _project_root = os.path.dirname(_app_dir)
    project_static_dir = os.path.join(_project_root, 'static')
    app = Flask(__name__, static_folder=project_static_dir, static_url_path='/static')
    app.config.from_object(config_class)
    # הקשחת cookie ה-session: לא נגיש ל-JavaScript בצד הלקוח, ולא נשלח בבקשות cross-site
    app.config.setdefault('SESSION_COOKIE_HTTPONLY', True)
    app.config.setdefault('SESSION_COOKIE_SAMESITE', 'Lax')
    CORS(app, supports_credentials=True)

    @app.route('/')
    def home():
        return render_template('index.html')

    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(recipe_bp, url_prefix='/api')

    return app
