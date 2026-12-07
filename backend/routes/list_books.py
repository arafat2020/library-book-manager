from flask import Blueprint, jsonify, request

from services.list_books import SORT_COLUMNS, list_books

from .auth_guard import require_auth
from .validation import parse_choice, parse_positive_int


blueprint = Blueprint("list_books", __name__)


@blueprint.get("/api/books")
@require_auth
def handle():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    sort = parse_choice(request.args.get("sort"), "Sort", SORT_COLUMNS.keys(), "title")
    order = parse_choice(request.args.get("order"), "Order", {"asc", "desc"}, "asc")
    page = parse_positive_int(request.args.get("page"), "Page", 1)
    per_page = parse_positive_int(request.args.get("per_page"), "Per page", 10, max_value=100)
    return jsonify(list_books(search, category, sort=sort, order=order, page=page, per_page=per_page))
