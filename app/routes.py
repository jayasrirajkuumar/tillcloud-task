from flask import jsonify
from app.controllers.store_controller import store_bp
from app.controllers.menu_controller import menu_bp
from app.controllers.order_controller import order_bp
from app.controllers.auth_controller import auth_bp


def register_routes(app):
    """Register all blueprints with the Flask app."""
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(store_bp, url_prefix="/api/stores")
    app.register_blueprint(menu_bp, url_prefix="/api/stores")
    app.register_blueprint(order_bp, url_prefix="/api/stores")

    # ── Root welcome route ────────────────────────────────────────
    @app.route("/")
    def index():
        return jsonify({
            "name": "TillCloud POS API",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "auth": {
                    "register": "POST /api/auth/register",
                    "login":    "POST /api/auth/login",
                },
                "stores": {
                    "list":   "GET  /api/stores",
                    "get":    "GET  /api/stores/<store_id>",
                },
                "menu": {
                    "list":   "GET    /api/stores/<store_id>/menu",
                    "add":    "POST   /api/stores/<store_id>/menu",
                    "update": "PUT    /api/stores/<store_id>/menu/<item_id>",
                    "delete": "DELETE /api/stores/<store_id>/menu/<item_id>",
                },
                "orders": {
                    "place":  "POST /api/stores/<store_id>/orders",
                    "list":   "GET  /api/stores/<store_id>/orders",
                    "get":    "GET  /api/stores/<store_id>/orders/<order_id>",
                },
            },
            "docs": "See README.md or import TillCloud_POS.postman_collection.json in Postman",
        })

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"}), 200
