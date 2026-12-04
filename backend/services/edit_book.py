from sqlalchemy import update

from database import database
from models import Book
from .book_lookup import get_book


def edit_book(book_id, fields):
    db = database()
    with db.begin():
        db.execute(update(Book).where(Book.id == book_id).values(**fields))
        return get_book(book_id).to_dict()
