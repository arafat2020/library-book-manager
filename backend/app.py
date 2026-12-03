import os
from pathlib import Path

from flask import Flask, abort, request
from flask_cors import CORS
from sqlalchemy import delete, func, or_, select, update
from werkzeug.exceptions import HTTPException

from database import database, init_database
from models import Book
from routes.validation import book_fields, json_object, required_text
from services.book_lookup import get_book


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("LIBRARY_DB", str(Path(app.instance_path) / "library.sqlite3"))
    )
    app.config.update(config or {})
    init_database(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.errorhandler(HTTPException)
    def json_error(error):
        response = error.get_response()
        response.data = app.json.dumps({"error": error.description})
        response.mimetype = "application/json"
        return response

    @app.url_value_preprocessor
    def validate_book_id(_endpoint, values):
        if values and "book_id" in values and values["book_id"] > 2**63 - 1:
            abort(404, "Book not found")

    @app.get("/api/books")
    def list_books():
        search = request.args.get("search", "").strip()
        category = request.args.get("category", "").strip()
        query = select(Book).order_by(Book.title.collate("NOCASE"), Book.id)
        if search:
            query = query.where(or_(
                func.instr(func.lower(Book.title), func.lower(search)) > 0,
                func.instr(func.lower(Book.author), func.lower(search)) > 0,
            ))
        if category:
            query = query.where(Book.category.collate("NOCASE") == category)
        return app.json.response([book.to_dict() for book in database().scalars(query)])

    @app.post("/api/books")
    def add_book():
        book = Book(**book_fields())
        db = database()
        with db.begin():
            db.add(book)
            db.flush()
            result = book.to_dict()
        return result, 201

    @app.get("/api/books/<int:book_id>")
    def read_book(book_id):
        return get_book(book_id).to_dict()

    @app.put("/api/books/<int:book_id>")
    def edit_book(book_id):
        fields = book_fields()
        db = database()
        with db.begin():
            db.execute(update(Book).where(Book.id == book_id).values(**fields))
            return get_book(book_id).to_dict()

    @app.delete("/api/books/<int:book_id>")
    def delete_book(book_id):
        db = database()
        with db.begin():
            deleted = db.execute(delete(Book).where(
                Book.id == book_id, Book.is_borrowed.is_(False)
            ))
            if not deleted.rowcount:
                get_book(book_id)
                abort(409, "Return this book before deleting it")
        return app.response_class(status=204, mimetype="application/json")

    @app.post("/api/books/<int:book_id>/borrow")
    def borrow_book(book_id):
        name = required_text(json_object(), "borrower_name")
        db = database()
        with db.begin():
            updated = db.execute(
                update(Book).where(Book.id == book_id, Book.is_borrowed.is_(False))
                .values(is_borrowed=True, borrower_name=name)
            )
            book = get_book(book_id)
            if not updated.rowcount:
                abort(409, "This book is already borrowed")
            return book.to_dict()

    @app.post("/api/books/<int:book_id>/return")
    def return_book(book_id):
        db = database()
        with db.begin():
            updated = db.execute(
                update(Book).where(Book.id == book_id, Book.is_borrowed.is_(True))
                .values(is_borrowed=False, borrower_name=None)
            )
            book = get_book(book_id)
            if not updated.rowcount:
                abort(409, "This book is already available")
            return book.to_dict()

    return app
