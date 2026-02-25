"""
StoreController – CRUD API for stores.
"""

from flask import Blueprint, request
from app.services.store_service import StoreService
from app.middleware import success_response, error_response, jwt_required, validate_store_access

store_bp = Blueprint("stores", __name__)


@store_bp.route("", methods=["GET"])
def list_stores():
    """GET /api/stores – List all active stores."""
    stores = StoreService.get_all_stores()
    return success_response(stores, message=f"{len(stores)} store(s) found.")


@store_bp.route("/<string:store_id>", methods=["GET"])
@jwt_required
def get_store(store_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """GET /api/stores/<store_id> – Get a single store by ID."""
    store = StoreService.get_store(store_id)
    if not store:
        return error_response(f"Store '{store_id}' not found.", 404)
    return success_response(store)
