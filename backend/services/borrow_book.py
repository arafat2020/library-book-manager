from sqlalchemy import update
from werkzeug.exceptions import Conflict

from database import database
from models import Book, Loan
from .book_lookup import get_book


def borrow_book(book_id, name):
    db = database()
    with db.begin():
        updated = db.execute(
            update(Book).where(Book.id == book_id, Book.is_borrowed.is_(False))
            .values(is_borrowed=True, borrower_name=name)
        )
        book = get_book(book_id)
        if not updated.rowcount:
            raise Conflict("This book is already borrowed")
        db.add(Loan(
            book_id=book.id,
            book_title=book.title,
            book_author=book.author,
            borrower_name=name,
        ))
        return book.to_dict()
