from sqlalchemy import func, or_, select

from database import database
from models import Book

from .pagination import paginate

SORT_COLUMNS = {
    "title": Book.title.collate("NOCASE"),
    "author": Book.author.collate("NOCASE"),
    "published_year": Book.published_year,
    "created_at": Book.created_at,
    "status": Book.is_borrowed,
}


def list_books(search, category, sort="title", order="asc", page=1, per_page=10):
    """Return paginated, filtered, and sorted books plus available categories."""
    db = database()
    column = SORT_COLUMNS[sort]
    primary_order = column.desc() if order == "desc" else column.asc()
    tie_breaker = Book.id.desc() if sort == "created_at" and order == "desc" else Book.id.asc()

    query = select(Book).order_by(primary_order, tie_breaker)
    if search:
        query = query.where(or_(
            func.instr(func.lower(Book.title), func.lower(search)) > 0,
            func.instr(func.lower(Book.author), func.lower(search)) > 0,
        ))
    if category:
        query = query.where(Book.category.collate("NOCASE") == category)

    result = paginate(db, query, page, per_page)
    categories_query = (
        select(Book.category)
        .where(Book.category != "")
        .distinct()
        .order_by(Book.category.collate("NOCASE"))
    )
    result["categories"] = list(db.scalars(categories_query))
    return result
