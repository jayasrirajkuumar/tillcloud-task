"""
utils/response.py – Standard JSON response helpers.

Centralised here so controllers stay clean and responses are consistent.
"""

from flask import jsonify


def success_response(data, message="Success", status_code=200):
    """Return a uniform success JSON envelope."""
    return jsonify({
        "success": True,
        "message": message,
        "data": data,
    }), status_code


def error_response(message, status_code=400, errors=None):
    """Return a uniform error JSON envelope."""
    body = {"success": False, "message": message}
    if errors:
        body["errors"] = errors
    return jsonify(body), status_code
