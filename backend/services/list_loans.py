from sqlalchemy import func, or_, select

from database import database
from models import Loan

from .book_lookup import get_book
from .pagination import paginate


def list_loans(search="", status="all", order="desc", page=1, per_page=10, book_id=None):
    """Return paginated loan history filtered by book, search query, and status."""
    db = database()
    book = get_book(book_id) if book_id is not None else None

    order_clauses = (
        (Loan.borrowed_at.asc(), Loan.id.asc())
        if order == "asc"
        else (Loan.borrowed_at.desc(), Loan.id.desc())
    )
    query = select(Loan).order_by(*order_clauses)

    if book_id is not None:
        query = query.where(Loan.book_id == book_id)
    if search:
        query = query.where(or_(
            func.instr(func.lower(Loan.book_title), func.lower(search)) > 0,
            func.instr(func.lower(Loan.book_author), func.lower(search)) > 0,
            func.instr(func.lower(Loan.borrower_name), func.lower(search)) > 0,
        ))
    if status == "borrowed":
        query = query.where(Loan.returned_at.is_(None))
    elif status == "returned":
        query = query.where(Loan.returned_at.is_not(None))

    result = paginate(db, query, page, per_page)
    if book is not None:
        result["book"] = book.to_dict()
    return result
