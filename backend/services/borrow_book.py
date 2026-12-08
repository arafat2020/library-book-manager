from sqlalchemy import update
from werkzeug.exceptions import Conflict

from database import database
from models import Book
from .book_lookup import get_book
from .get_member_by_id import get_member


def borrow_book(book_id, borrower_id):
    db = database()
    member = get_member(borrower_id)
    if not member:
        raise Conflict("Member not found")
    with db.begin():
        updated = db.execute(
            update(Book).where(Book.id == book_id, Book.is_borrowed.is_(False))
            .values(is_borrowed=True, borrower_id=borrower_id)
        )
        book = get_book(book_id)
        if not updated.rowcount:
            raise Conflict("This book is already borrowed")
        return book.to_dict()
