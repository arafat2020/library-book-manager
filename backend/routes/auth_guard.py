from functools import wraps

from flask import abort, g, request

from services.auth import authenticate_token


def extract_bearer_token():
    """Extract the bearer token from the Authorization header."""
    header = request.headers.get("Authorization", "")
    parts = header.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        return None
    return parts[1].strip()


def require_auth(view):
    """Require a valid bearer token before invoking a route handler."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        token = extract_bearer_token()
        if not token:
            abort(401, "Authentication required")
        g.current_user = authenticate_token(token)
        g.auth_token = token
        return view(*args, **kwargs)

    return wrapped
