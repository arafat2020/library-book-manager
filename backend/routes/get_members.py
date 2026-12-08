from flask import Blueprint

from services.get_members import get_members

blueprint = Blueprint("get_members", __name__)

@blueprint.get("/api/members")
def handle():
    return get_members()