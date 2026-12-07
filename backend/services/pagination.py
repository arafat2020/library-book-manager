import math

from sqlalchemy import func, select


def paginate(db, query, page, per_page):
    """Execute a SQLAlchemy select query and return a paginated response payload."""
    total = db.scalar(select(func.count()).select_from(query.order_by(None).subquery())) or 0
    total_pages = math.ceil(total / per_page) if total else 0
    offset = (page - 1) * per_page
    items = [row.to_dict() for row in db.scalars(query.limit(per_page).offset(offset))]
    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }
