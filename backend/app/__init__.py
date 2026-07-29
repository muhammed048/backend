from app.models import db
from app.routes.auth import auth_bp
from app.routes.tasks import tasks_bp
from app.routes.goals import goals_bp
from app.routes.chat import chat_bp
from flask import Flask
from flask_jwt_extended import JWTManager
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    jwt=JWTManager(app)

    db.init_app(app)
    with app.app_context():
        db.create_all()
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(chat_bp)
    
    
    return app