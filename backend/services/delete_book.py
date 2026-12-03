from sqlalchemy import delete
from werkzeug.exceptions import Conflict

from database import database
from models import Book
from .book_lookup import get_book


def delete_book(book_id):
    db = database()
    with db.begin():
        deleted = db.execute(delete(Book).where(
            Book.id == book_id, Book.is_borrowed.is_(False)
        ))
        if not deleted.rowcount:
            get_book(book_id)
            raise Conflict("Return this book before deleting it")
