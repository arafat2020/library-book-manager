import os
from datetime import date
from pathlib import Path

from flask import Flask, abort, current_app, g, request
from flask_cors import CORS
from sqlalchemy import URL, create_engine, delete, func, or_, select, update
from sqlalchemy.orm import Session
from werkzeug.exceptions import HTTPException

from models import Base, Book


def database():
    if "db" not in g:
        g.db = Session(current_app.extensions["library_engine"])
    return g.db


def get_book(book_id):
    book = database().get(Book, book_id)
    if book is None:
        abort(404, "Book not found")
    return book


def json_object():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, "Send a JSON object")
    return data


def required_text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        abort(400, f"{field.replace('_', ' ').capitalize()} is required")
    value = value.strip()
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        abort(400, f"{field.replace('_', ' ').capitalize()} contains invalid Unicode")
    return value


def book_fields():
    data = json_object()
    title = required_text(data, "title")
    author = required_text(data, "author")
    category = data.get("category", "")
    if not isinstance(category, str):
        abort(400, "Category must be text")
    if category.strip():
        category = required_text(data, "category")
    else:
        category = ""
    year = data.get("published_year")
    current_year = date.today().year
    if type(year) is not int or not 1900 <= year <= current_year:
        abort(400, f"Published year must be an integer between 1900 and {current_year}")
    return {
        "title": title,
        "author": author,
        "category": category,
        "published_year": year,
    }


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("LIBRARY_DB", str(Path(app.instance_path) / "library.sqlite3"))
    )
    app.config.update(config or {})
    db_path = Path(app.config["DATABASE"])
    db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(URL.create("sqlite", database=str(db_path)))
    Base.metadata.create_all(engine)
    app.extensions["library_engine"] = engine
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.teardown_appcontext
    def close_database(_error):
        session = g.pop("db", None)
        if session is not None:
            session.close()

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
