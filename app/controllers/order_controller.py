"""
OrderController – Order placement and retrieval APIs.

The controller is intentionally thin:
  - It accepts input
  - Delegates ALL business logic to OrderService
  - Returns the result

Deal calculation is NEVER done here.
"""

from flask import Blueprint, request
from app.services.order_service import OrderService
from app.services.store_service import StoreService
from app.middleware import (
    success_response, error_response, jwt_required, require_json_fields,
    validate_store_access
)

order_bp = Blueprint("orders", __name__)


@order_bp.route("/<string:store_id>/orders", methods=["POST"])
@jwt_required
@require_json_fields(["items"])
def place_order(store_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """
    POST /api/stores/<store_id>/orders
    Place a new order for a store.

    Body:
        items  (list) – e.g. [{"item_id": "...", "quantity": 2}]

    Response includes:
        - Resolved item names + prices
        - Subtotal (before deal)
        - Total  (after deal if applicable)
        - deal_applied (bool)
        - deal_name  (str | null)
        - savings    (float)
    """
    # Ensure the target store exists
    if not StoreService.get_store(store_id):
        return error_response(f"Store '{store_id}' not found.", 404)

    data = request.get_json()
    items = data.get("items", [])

    if not isinstance(items, list) or len(items) == 0:
        return error_response("'items' must be a non-empty list.", 400)

    try:
        order = OrderService.place_order(store_id=store_id, requested_items=items)
        return success_response(order, message="Order placed successfully.", status_code=201)
    except ValueError as e:
        return error_response(str(e), 400)


@order_bp.route("/<string:store_id>/orders", methods=["GET"])
@jwt_required
def list_orders(store_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """
    GET /api/stores/<store_id>/orders
    List all orders for a store (newest first).
    """
    if not StoreService.get_store(store_id):
        return error_response(f"Store '{store_id}' not found.", 404)

    orders = OrderService.get_store_orders(store_id)
    return success_response(orders, message=f"{len(orders)} order(s) found.")


@order_bp.route("/<string:store_id>/orders/<string:order_id>", methods=["GET"])
@jwt_required
def get_order(store_id, order_id):
    auth_error = validate_store_access(store_id)
    if auth_error:
        return auth_error
    """
    GET /api/stores/<store_id>/orders/<order_id>
    Retrieve a single order by ID (store-scoped).
    """
    if not StoreService.get_store(store_id):
        return error_response(f"Store '{store_id}' not found.", 404)

    order = OrderService.get_order(store_id, order_id)
    if not order:
        return error_response(f"Order '{order_id}' not found for this store.", 404)

    return success_response(order)
