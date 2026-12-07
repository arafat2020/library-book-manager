from flask import Blueprint

from services.add_book import add_book

from .auth_guard import require_auth
from .validation import book_fields


blueprint = Blueprint("add_book", __name__)


@blueprint.post("/api/books")
@require_auth
def handle():
    return add_book(book_fields()), 201
