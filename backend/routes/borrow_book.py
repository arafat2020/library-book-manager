from flask import Blueprint

from services.borrow_book import borrow_book

from .validation import json_object, required_text


blueprint = Blueprint("borrow_book", __name__)


@blueprint.post("/api/books/<int:book_id>/borrow")
def handle(book_id):
    name = required_text(json_object(), "borrower_name")
    return borrow_book(book_id, name)
