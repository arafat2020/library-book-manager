import pytest

from app import create_app
from database import database
from seed import seed

BOOK = {"title": "Kindred", "author": "Octavia E. Butler", "category": "Fiction", "published_year": 1979}


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": tmp_path / "test.sqlite3"})


@pytest.fixture
def client(app):
    return app.test_client()


def test_add_book(client):
    response = client.post("/api/books", json=BOOK)
    assert response.status_code == 201
    book = response.json
    assert book == {**BOOK, "id": book["id"], "is_borrowed": False,
                    "borrower_name": None, "created_at": book["created_at"]}
    assert client.get(f"/api/books/{book['id']}").json == book


def test_loan_lifecycle(client):
    book = client.post("/api/books", json=BOOK).json
    path = f"/api/books/{book['id']}"
    assert client.post(f"{path}/return").status_code == 409
    assert client.post(f"{path}/borrow", json={"borrower_name": "  Jo  "}).json["borrower_name"] == "Jo"
    assert client.post(f"{path}/borrow", json={"borrower_name": "Sam"}).status_code == 409
    assert client.delete(path).status_code == 409
    assert client.put(path, json={**BOOK, "title": "Kindred revised"}).json["borrower_name"] == "Jo"
    returned = client.post(f"{path}/return").json
    assert returned["is_borrowed"] is False
    assert returned["borrower_name"] is None
    response = client.delete(path)
    assert (response.status_code, response.data) == (204, b"")
    assert client.get(path).status_code == 404


@pytest.mark.parametrize("body", [[], {}, {**BOOK, "title": " "}, {**BOOK, "author": 1},
                                   {**BOOK, "published_year": True}, {**BOOK, "published_year": 1899},
                                   {**BOOK, "published_year": 10000}, {**BOOK, "title": "\ud800"}])
def test_invalid_input(client, body):
    response = client.post("/api/books", json=body)
    assert response.status_code == 400
    assert response.json["error"]


def test_filter_and_seed(app, client):
    with app.app_context():
        seed(database())
        seed(database())
    assert len(client.get("/api/books").json) == 10
    results = client.get("/api/books?search=hawking&category=science").json
    assert [book["title"] for book in results] == ["A Brief History of Time"]
    assert client.get("/api/books?search=hawking&category=history").json == []


def test_errors_and_cors(client):
    assert client.get("/api/books/9999999999999999999999").status_code == 404
    assert client.post("/api/books", data="{", content_type="application/json").json["error"]
    response = client.options("/api/books", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST",
    })
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
