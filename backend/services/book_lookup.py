from werkzeug.exceptions import NotFound

from database import database
from models import Book


def get_book(book_id):
    book = database().get(Book, book_id)
    if book is None:
        raise NotFound("Book not found")
    return book
