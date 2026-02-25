"""
MenuController – Per-store menu management APIs.

All routes are scoped under /api/stores/<store_id>/menu
to enforce multi-tenant isolation.
"""

from flask import Blueprint, request
from app.services.menu_service import MenuService
from app.middleware import (
    success_response, error_response,
    jwt_required, require_json_fields,
    validate_store_access
)

menu_bp = Blueprint("menu", __name__)


@menu_bp.route("/<string:store_id>/menu", methods=["GET"])
def get_menu(store_id):
    """
    GET /api/stores/<store_id>/menu
    Returns all available menu items for the given store.
    """
    try:
        items = MenuService.get_menu(store_id)
        return success_response(items, message=f"{len(items)} item(s) found.")
    except ValueError as e:
        return error_response(str(e), 404)


@menu_bp.route("/<string:store_id>/menu", methods=["POST"])
@jwt_required
@require_json_fields(["name", "price", "category"])
def add_menu_item(store_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """
    POST /api/stores/<store_id>/menu
    Add a new menu item to this store's menu.

    Body:
        name        (str)   – Item name
        price       (float) – Price in USD
        category    (str)   – e.g. 'Pizza', 'Drinks'
        description (str)   – Optional description
    """
    data = request.get_json()
    try:
        item = MenuService.add_item(
            store_id=store_id,
            name=data["name"].strip(),
            price=float(data["price"]),
            category=data["category"].strip(),
            description=data.get("description", "").strip(),
        )
        return success_response(item, message="Menu item added.", status_code=201)
    except ValueError as e:
        return error_response(str(e), 400)


@menu_bp.route("/<string:store_id>/menu/<string:item_id>", methods=["PUT"])
@jwt_required
def update_menu_item(store_id, item_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """
    PUT /api/stores/<store_id>/menu/<item_id>
    Update fields on an existing menu item (partial update supported).

    Body (any subset of):
        name, price, category, description, is_available
    """
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON.", 400)

    try:
        item = MenuService.update_item(store_id, item_id, data)
        return success_response(item, message="Menu item updated.")
    except ValueError as e:
        return error_response(str(e), 404)


@menu_bp.route("/<string:store_id>/menu/<string:item_id>", methods=["DELETE"])
@jwt_required
def delete_menu_item(store_id, item_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """
    DELETE /api/stores/<store_id>/menu/<item_id>
    Soft-delete a menu item (marks is_available = false).
    """
    try:
        MenuService.delete_item(store_id, item_id)
        return success_response(None, message="Menu item removed from menu.")
    except ValueError as e:
        return error_response(str(e), 404)
