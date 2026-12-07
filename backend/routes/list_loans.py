from flask import Blueprint, jsonify, request

from services.list_loans import list_loans

from .auth_guard import require_auth
from .validation import parse_choice, parse_positive_int


blueprint = Blueprint("list_loans", __name__)


def _query_loans(book_id=None):
    search = request.args.get("search", "").strip()
    status = parse_choice(request.args.get("status"), "Status", {"all", "borrowed", "returned"}, "all")
    order = parse_choice(request.args.get("order"), "Order", {"asc", "desc"}, "desc")
    page = parse_positive_int(request.args.get("page"), "Page", 1)
    per_page = parse_positive_int(request.args.get("per_page"), "Per page", 10, max_value=100)
    return jsonify(list_loans(
        search=search,
        status=status,
        order=order,
        page=page,
        per_page=per_page,
        book_id=book_id,
    ))


@blueprint.get("/api/loans")
@require_auth
def handle_all():
    book_id_raw = request.args.get("book_id")
    book_id = (
        parse_positive_int(book_id_raw, "Book ID", None)
        if book_id_raw is not None and book_id_raw.strip()
        else None
    )
    return _query_loans(book_id=book_id)


@blueprint.get("/api/books/<int:book_id>/loans")
@require_auth
def handle_book(book_id):
    return _query_loans(book_id=book_id)
