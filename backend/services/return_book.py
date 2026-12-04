from sqlalchemy import update
from werkzeug.exceptions import Conflict

from database import database
from models import Book
from .book_lookup import get_book


def return_book(book_id):
    db = database()
    with db.begin():
        updated = db.execute(
            update(Book).where(Book.id == book_id, Book.is_borrowed.is_(True))
            .values(is_borrowed=False, borrower_name=None)
        )
        book = get_book(book_id)
        if not updated.rowcount:
            raise Conflict("This book is already available")
        return book.to_dict()
