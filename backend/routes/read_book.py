from flask import Blueprint

from services.read_book import read_book


blueprint = Blueprint("read_book", __name__)


@blueprint.get("/api/books/<int:book_id>")
def handle(book_id):
    return read_book(book_id)
