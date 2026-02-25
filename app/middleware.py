"""
app/middleware.py – Re-exports from utils for backward compatibility.
JWT helpers, validators, and response helpers have been moved to app/utils/.
"""

# Re-export everything so existing controllers need no changes
from app.utils.response   import success_response, error_response          # noqa: F401
from app.utils.validators import require_json_fields                        # noqa: F401
from app.utils.jwt_helper  import generate_token, decode_token, jwt_required  # noqa: F401
from app.utils.auth_utils  import validate_store_access                      # noqa: F401
