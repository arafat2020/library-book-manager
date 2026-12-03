# Flask and SQLAlchemy by request

Use this guide to follow an API request from HTTP to SQLite. The [project walkthrough](working-on-the-project.md) explains how AngularJS calls the API.

## Flask starts the app and registers the endpoints

Flask is the Python web framework that matches a request's URL and method to a function. [create_app()](../backend/app.py) builds the Flask application, initializes the database, enables CORS for API URLs, and registers the route blueprints. An app factory lets tests create their own app with a temporary database.

A blueprint groups Flask route definitions so the app factory can register them. This project has one route file and one service file for each endpoint.

| Request | Route | Service |
| --- | --- | --- |
| `GET /api/books` | [list](../backend/routes/list_books.py) | [list](../backend/services/list_books.py) |
| `POST /api/books` | [add](../backend/routes/add_book.py) | [add](../backend/services/add_book.py) |
| `GET /api/books/<id>` | [read](../backend/routes/read_book.py) | [read](../backend/services/read_book.py) |
| `PUT /api/books/<id>` | [edit](../backend/routes/edit_book.py) | [edit](../backend/services/edit_book.py) |
| `DELETE /api/books/<id>` | [delete](../backend/routes/delete_book.py) | [delete](../backend/services/delete_book.py) |
| `POST /api/books/<id>/borrow` | [borrow](../backend/routes/borrow_book.py) | [borrow](../backend/services/borrow_book.py) |
| `POST /api/books/<id>/return` | [return](../backend/routes/return_book.py) | [return](../backend/services/return_book.py) |

For a new endpoint, write the route and service, register the new blueprint in the app factory, and add a test. Run `uv run --locked flask --app app routes` in `backend` to see the registered methods and URL patterns.

## Requests, validation, and responses

A query parameter is part of the URL, such as `?category=Science`. Flask exposes it through `request.args`. A request body carries data such as the title or borrower name. [validation.py](../backend/routes/validation.py) reads JSON, rejects invalid types and required fields, and checks the allowed publication year.

Routes handle HTTP details and call services with the values they need. A dictionary returned by a Flask route becomes JSON. [app.py](../backend/app.py) turns HTTP exceptions into JSON with an `error` property. The frontend displays that message.

| Status | When it appears here |
| --- | --- |
| `200 OK` | Listing, reading, editing, borrowing, or returning succeeds. |
| `201 Created` | A new book was saved. |
| `204 No Content` | A book was deleted. The response body is empty. |
| `400 Bad Request` | The request body or a field is invalid. |
| `404 Not Found` | The requested route or book does not exist. |
| `409 Conflict` | The book exists, but its loan status prevents the operation. |

With Flask running, use curl to check the API directly.

```sh
curl -i 'http://127.0.0.1:5000/api/books?search=hawking'
curl -i -X POST 'http://127.0.0.1:5000/api/books' \
  -H 'Content-Type: application/json' \
  -d '{"title":"Practice Book","author":"Asha","category":"Reference","published_year":2024}'
```

The second command adds a book to your current local database. Use its returned `id` in a follow-up request, or delete it from the catalogue after practicing.

## The ORM, sessions, and transactions

SQLAlchemy is the object-relational mapper (ORM). It maps Python classes to database tables. [Book](../backend/models/book.py) represents one row of the `books` table, and `to_dict()` converts that row into the API's response shape. SQLite is the database that stores it on disk.

The SQLAlchemy engine knows how to connect to SQLite. A session executes queries and tracks changes. [database.py](../backend/database.py) creates a session on first use and closes it when Flask tears down the app context. Service code calls `database()` to work with that session. The catalogue service builds a `select(Book)` query and adds conditions for search and category before executing it.

Write services use `with db.begin():` to group database work in a transaction. A successful block commits the write. An exception rolls it back. The borrow service includes `is_borrowed = false` in the update condition itself. If two users try to borrow the same book, the second update cannot overwrite the first borrower's name. The service checks the affected row count to detect the conflict. Return and delete use the same conditional-write idea.

## Data and tests

[seed.py](../backend/seed.py) inserts sample data through SQLAlchemy. Running it again skips existing sample books with the same title and author. The normal database is created if missing. SQLAlchemy's `create_all()` creates missing tables and leaves existing table definitions in place. Plan a migration if a change needs a new column or alters an existing table.

[test_app.py](../backend/test_app.py) creates an app with a temporary SQLite file. Flask's test client sends requests in the test process, so the tests run without starting either server or changing your local library. When you change an API rule, assert the status code, the JSON response, and the stored state when it matters. For example, a failed second borrow should leave the first borrower's name in place.

From `backend`, run the whole suite or focus on the loan flow.

```sh
uv run --locked python -m pytest -q
uv run --locked python -m pytest -q -k loan_lifecycle
```
