from database import database
from models import Book


def add_book(fields):
    book = Book(**fields)
    db = database()
    with db.begin():
        db.add(book)
        db.flush()
        result = book.to_dict()
    return result
