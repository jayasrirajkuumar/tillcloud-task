"""
AuthController – Store registration and login with JWT.
"""

from flask import Blueprint, request
from app.services.store_service import StoreService
from app.middleware import (
    success_response, error_response, generate_token, require_json_fields
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
@require_json_fields(["name", "location", "owner_email", "password"])
def register():
    """
    Register a new store.

    Body:
        name         (str) – Store name
        location     (str) – City / address
        owner_email  (str) – Unique email (used as login)
        password     (str) – Store login password
    """
    data = request.get_json()
    try:
        store = StoreService.create_store(
            name=data["name"].strip(),
            location=data["location"].strip(),
            owner_email=data["owner_email"].strip().lower(),
            password=data["password"],
        )
        token = generate_token(store["id"], store["name"])
        return success_response(
            {"store": store, "token": token},
            message="Store registered successfully.",
            status_code=201,
        )
    except ValueError as e:
        return error_response(str(e), 409)


@auth_bp.route("/login", methods=["POST"])
@require_json_fields(["owner_email", "password"])
def login():
    """
    Authenticate a store and return a JWT token.

    Body:
        owner_email  (str)
        password     (str)
    """
    data = request.get_json()
    store = StoreService.verify_password(
        email=data["owner_email"].strip().lower(),
        password=data["password"],
    )
    if not store:
        return error_response("Invalid email or password.", 401)

    token = generate_token(store["id"], store["name"])
    return success_response(
        {"store": store, "token": token},
        message="Login successful.",
    )
