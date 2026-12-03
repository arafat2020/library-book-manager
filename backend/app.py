import os
import sqlite3
from datetime import date
from pathlib import Path

from flask import Flask, abort, current_app, g, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException


def database():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def serialize(row):
    book = dict(row)
    book["is_borrowed"] = bool(book["is_borrowed"])
    return book


def get_book(book_id):
    row = database().execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if row is None:
        abort(404, "Book not found")
    return serialize(row)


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
    return title, author, category, year


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("LIBRARY_DB", str(Path(app.instance_path) / "library.sqlite3"))
    )
    app.config.update(config or {})
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.teardown_appcontext
    def close_database(_error):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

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
        rows = database().execute(
            """
            SELECT * FROM books
            WHERE (? = '' OR instr(lower(title), lower(?)) > 0
                           OR instr(lower(author), lower(?)) > 0)
              AND (? = '' OR category COLLATE NOCASE = ?)
            ORDER BY title COLLATE NOCASE, id
            """,
            (search, search, search, category, category),
        )
        return app.json.response([serialize(row) for row in rows])

    @app.post("/api/books")
    def add_book():
        fields = book_fields()
        db = database()
        with db:
            cursor = db.execute(
                "INSERT INTO books (title, author, category, published_year) VALUES (?, ?, ?, ?)",
                fields,
            )
            book = get_book(cursor.lastrowid)
        return book, 201

    @app.get("/api/books/<int:book_id>")
    def read_book(book_id):
        return get_book(book_id)

    @app.put("/api/books/<int:book_id>")
    def edit_book(book_id):
        fields = book_fields()
        db = database()
        with db:
            db.execute(
                "UPDATE books SET title = ?, author = ?, category = ?, published_year = ? WHERE id = ?",
                (*fields, book_id),
            )
            return get_book(book_id)

    @app.delete("/api/books/<int:book_id>")
    def delete_book(book_id):
        db = database()
        with db:
            deleted = db.execute("DELETE FROM books WHERE id = ? AND is_borrowed = 0", (book_id,))
            if not deleted.rowcount:
                get_book(book_id)
                abort(409, "Return this book before deleting it")
        return app.response_class(status=204, mimetype="application/json")

    @app.post("/api/books/<int:book_id>/borrow")
    def borrow_book(book_id):
        name = required_text(json_object(), "borrower_name")
        db = database()
        with db:
            updated = db.execute(
                "UPDATE books SET is_borrowed = 1, borrower_name = ? WHERE id = ? AND is_borrowed = 0",
                (name, book_id),
            )
            book = get_book(book_id)
            if not updated.rowcount:
                abort(409, "This book is already borrowed")
            return book

    @app.post("/api/books/<int:book_id>/return")
    def return_book(book_id):
        db = database()
        with db:
            updated = db.execute(
                "UPDATE books SET is_borrowed = 0, borrower_name = NULL WHERE id = ? AND is_borrowed = 1",
                (book_id,),
            )
            book = get_book(book_id)
            if not updated.rowcount:
                abort(409, "This book is already available")
            return book

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with app.app_context(), database() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT '',
                published_year INTEGER NOT NULL,
                is_borrowed INTEGER NOT NULL DEFAULT 0 CHECK (is_borrowed IN (0, 1)),
                borrower_name TEXT,
                created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
                CHECK ((is_borrowed = 0 AND borrower_name IS NULL)
                    OR (is_borrowed = 1 AND borrower_name IS NOT NULL))
            )
        """)
    return app
