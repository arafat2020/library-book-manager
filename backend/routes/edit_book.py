from flask import Blueprint

from services.edit_book import edit_book

from .auth_guard import require_auth
from .validation import book_fields


blueprint = Blueprint("edit_book", __name__)


@blueprint.put("/api/books/<int:book_id>")
@require_auth
def handle(book_id):
    return edit_book(book_id, book_fields())
