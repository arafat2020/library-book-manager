from flask import Blueprint

from services.edit_book import edit_book

from .validation import book_fields


blueprint = Blueprint("edit_book", __name__)


@blueprint.put("/api/books/<int:book_id>")
def handle(book_id):
    return edit_book(book_id, book_fields())
