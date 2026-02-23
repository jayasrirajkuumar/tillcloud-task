# app/__init__.py
from flask import Flask
from config import Config
from database import init_db
from app.routes import register_routes


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database
    init_db(app)

    # Register all blueprints / routes
    register_routes(app)

    return app
