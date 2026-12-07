from sqlalchemy import update

from database import database
from models import Book, Loan
from .book_lookup import get_book


def edit_book(book_id, fields):
    db = database()
    with db.begin():
        db.execute(update(Book).where(Book.id == book_id).values(**fields))
        book = get_book(book_id)
        db.execute(
            update(Loan)
            .where(Loan.book_id == book_id)
            .values(book_title=book.title, book_author=book.author)
        )
        return book.to_dict()
