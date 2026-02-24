"""
utils/validators.py – Reusable input validation helpers.
"""

from functools import wraps
from flask import request
from app.utils.response import error_response


def require_json_fields(required_fields: list):
    """
    Decorator factory – validates that the JSON body contains all required fields.
    Returns 400 with a descriptive error message if any are missing or empty.
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            data = request.get_json(silent=True)
            if not data:
                return error_response("Request body must be valid JSON.", 400)
            missing = [
                field for field in required_fields
                if field not in data or data[field] in ("", None)
            ]
            if missing:
                return error_response(
                    f"Missing required fields: {', '.join(missing)}", 400
                )
            return f(*args, **kwargs)
        return wrapper
    return decorator
