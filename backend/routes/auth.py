from flask import Blueprint, current_app, g

from services.auth import login_user, logout_token, register_user

from .auth_guard import require_auth
from .validation import login_fields, register_fields


blueprint = Blueprint("auth", __name__)


@blueprint.post("/api/auth/register")
def handle_register():
    fields = register_fields()
    return register_user(fields["username"], fields["password"], fields["display_name"]), 201


@blueprint.post("/api/auth/login")
def handle_login():
    fields = login_fields()
    return login_user(fields["username"], fields["password"])


@blueprint.post("/api/auth/logout")
@require_auth
def handle_logout():
    logout_token(g.auth_token)
    return current_app.response_class(status=204, mimetype="application/json")


@blueprint.get("/api/auth/me")
@require_auth
def handle_me():
    return {"user": g.current_user}
