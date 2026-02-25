"""
utils/auth_utils.py – Store access authorization validation.
"""

from flask import request
from app.utils.response import error_response

def validate_store_access(store_id: str):
    """
    Validate that the authenticated store_id matches the requested store_id.
    Should be called within routes that are decorated with @jwt_required.
    
    Returns a 403 error response if not authorized, else None.
    """
    # request.store_id is set by jwt_required decorator in jwt_helper.py
    authenticated_store_id = getattr(request, 'store_id', None)
    
    if not authenticated_store_id:
        return error_response("Token not found or invalid identity.", 401)

    if str(authenticated_store_id) != str(store_id):
        return error_response("Access forbidden: You cannot access another store's data.", 403)
    
    return None
