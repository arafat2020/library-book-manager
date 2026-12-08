import os
from pathlib import Path

from flask import Flask, abort
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from database import init_database
from routes.add_book import blueprint as add_book_route
from routes.borrow_book import blueprint as borrow_book_route
from routes.delete_book import blueprint as delete_book_route
from routes.edit_book import blueprint as edit_book_route
from routes.list_books import blueprint as list_books_route
from routes.read_book import blueprint as read_book_route
from routes.return_book import blueprint as return_book_route
from routes.get_members import blueprint as get_members_route
from routes.add_member import blueprint as add_member_route


import utils.transport
import utils.session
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

    app.register_blueprint(list_books_route)
    app.register_blueprint(add_book_route)
    app.register_blueprint(read_book_route)
    app.register_blueprint(edit_book_route)
    app.register_blueprint(delete_book_route)
    app.register_blueprint(borrow_book_route)
    app.register_blueprint(return_book_route)
    app.register_blueprint(get_members_route)
    app.register_blueprint(add_member_route)

    return app
