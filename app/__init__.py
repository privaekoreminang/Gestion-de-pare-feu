from flask import Flask
from app.config import Config

def create_app():
    app = Flask(__name__)

    # Enregistrement des routes
    from app.routes.dashboard import dashboard_bp
    from app.routes.api import api_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    return app