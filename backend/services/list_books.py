from sqlalchemy import func, or_, select

from database import database
from models import Book


def list_books(search, category):
    query = select(Book).order_by(Book.title.collate("NOCASE"), Book.id)
    if search:
        query = query.where(or_(
            func.instr(func.lower(Book.title), func.lower(search)) > 0,
            func.instr(func.lower(Book.author), func.lower(search)) > 0,
        ))
    if category:
        query = query.where(Book.category.collate("NOCASE") == category)
    return [book.to_dict() for book in database().scalars(query)]
