from flask import Blueprint

from services.add_book import add_book

from .validation import book_fields


blueprint = Blueprint("add_book", __name__)


@blueprint.post("/api/books")
def handle():
    return add_book(book_fields()), 201
