from flask import Blueprint

from services.add_member import add_member

from .validation import member_fields

blueprint = Blueprint("add_member", __name__)

@blueprint.post("/api/members")
def handle():
    fields = member_fields()
    return add_member(fields)