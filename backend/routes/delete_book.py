from flask import Blueprint, current_app

from services.delete_book import delete_book

from .auth_guard import require_auth


blueprint = Blueprint("delete_book", __name__)


@blueprint.delete("/api/books/<int:book_id>")
@require_auth
def handle(book_id):
    delete_book(book_id)
    return current_app.response_class(status=204, mimetype="application/json")
