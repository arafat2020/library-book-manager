from flask import Blueprint

from services.return_book import return_book


blueprint = Blueprint("return_book", __name__)


@blueprint.post("/api/books/<int:book_id>/return")
def handle(book_id):
    return return_book(book_id)
