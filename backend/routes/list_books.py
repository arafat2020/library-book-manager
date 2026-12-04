from flask import Blueprint, jsonify, request

from services.list_books import list_books


blueprint = Blueprint("list_books", __name__)


@blueprint.get("/api/books")
def handle():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    return jsonify(list_books(search, category))
