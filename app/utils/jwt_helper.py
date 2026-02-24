"""
utils/jwt_helper.py – JWT token generation and verification helpers.
"""

import jwt
import datetime
from functools import wraps
from flask import request
from config.settings import Config
from app.utils.response import error_response


def generate_token(store_id: str, store_name: str) -> str:
    """Generate a signed JWT for the given store."""
    payload = {
        "store_id": store_id,
        "store_name": store_name,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
        "iat": datetime.datetime.utcnow(),
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")


def decode_token(token: str) -> dict | None:
    """Decode and validate a JWT. Returns payload or None on failure."""
    try:
        return jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def jwt_required(f):
    """Route decorator – enforces valid Bearer token in Authorization header."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return error_response("Missing or invalid Authorization header.", 401)
        token = auth_header.split(" ", 1)[1]
        payload = decode_token(token)
        if payload is None:
            return error_response("Token is invalid or expired.", 401)
        request.store_id = payload["store_id"]
        request.store_name = payload["store_name"]
        return f(*args, **kwargs)
    return decorated
