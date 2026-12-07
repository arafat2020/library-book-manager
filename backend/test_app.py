from sqlalchemy import update
import pytest

from app import create_app
from database import database
from models import AuthToken
from seed import seed

BOOK = {"title": "Kindred", "author": "Octavia E. Butler", "category": "Fiction", "published_year": 1979}


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": tmp_path / "test.sqlite3"})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_headers(client):
    response = client.post("/api/auth/register", json={
        "username": "staff1",
        "password": "password123",
        "display_name": "Staff One",
    })
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json['token']}"}


def test_register_login_me_and_logout(client):
    reg = client.post("/api/auth/register", json={
        "username": "  Asha  ",
        "password": "secret-password",
        "display_name": "Asha Rao",
    })
    assert reg.status_code == 201
    data = reg.json
    assert data["user"]["username"] == "asha"
    assert data["user"]["display_name"] == "Asha Rao"
    assert "password_hash" not in data["user"]
    headers = {"Authorization": f"Bearer {data['token']}"}

    dup = client.post("/api/auth/register", json={
        "username": "ASHA",
        "password": "another-password",
    })
    assert dup.status_code == 409

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json["user"]["username"] == "asha"

    assert client.post("/api/auth/login", json={
        "username": "asha", "password": "wrong-password",
    }).status_code == 401
    assert client.post("/api/auth/login", json={
        "username": "nobody", "password": "secret-password",
    }).status_code == 401

    login = client.post("/api/auth/login", json={
        "username": "ASHA", "password": "secret-password",
    })
    assert login.status_code == 200
    login_headers = {"Authorization": f"Bearer {login.json['token']}"}

    logout = client.post("/api/auth/logout", headers=login_headers)
    assert (logout.status_code, logout.data) == (204, b"")
    assert client.get("/api/auth/me", headers=login_headers).status_code == 401
    assert client.get("/api/auth/me", headers=headers).status_code == 200


def test_expired_token_is_rejected(app, client, auth_headers):
    with app.app_context():
        db = database()
        with db.begin():
            db.execute(update(AuthToken).values(expires_at="2000-01-01T00:00:00Z"))
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 401
    assert "expired" in response.json["error"].lower()


@pytest.mark.parametrize("body", [
    {},
    {"username": "ab", "password": "password123"},
    {"username": "bad user", "password": "password123"},
    {"username": "validuser", "password": "123"},
    {"username": "validuser", "password": "password123", "display_name": 42},
])
def test_invalid_auth_input(client, body):
    response = client.post("/api/auth/register", json=body)
    assert response.status_code == 400
    assert response.json["error"]


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/auth/me"),
    ("POST", "/api/auth/logout"),
    ("GET", "/api/books"),
    ("POST", "/api/books"),
    ("GET", "/api/books/1"),
    ("PUT", "/api/books/1"),
    ("DELETE", "/api/books/1"),
    ("POST", "/api/books/1/borrow"),
    ("POST", "/api/books/1/return"),
])
def test_protected_endpoints_require_auth(client, method, path):
    response = client.open(path, method=method)
    assert response.status_code == 401
    assert response.json["error"]


def test_add_book(client, auth_headers):
    response = client.post("/api/books", json=BOOK, headers=auth_headers)
    assert response.status_code == 201
    book = response.json
    assert book == {**BOOK, "id": book["id"], "is_borrowed": False,
                    "borrower_name": None, "created_at": book["created_at"]}
    assert client.get(f"/api/books/{book['id']}", headers=auth_headers).json == book


def test_loan_lifecycle(client, auth_headers):
    book = client.post("/api/books", json=BOOK, headers=auth_headers).json
    path = f"/api/books/{book['id']}"
    assert client.post(f"{path}/return", headers=auth_headers).status_code == 409
    assert client.post(
        f"{path}/borrow", json={"borrower_name": "  Jo  "}, headers=auth_headers
    ).json["borrower_name"] == "Jo"
    assert client.post(
        f"{path}/borrow", json={"borrower_name": "Sam"}, headers=auth_headers
    ).status_code == 409
    assert client.delete(path, headers=auth_headers).status_code == 409
    assert client.put(
        path, json={**BOOK, "title": "Kindred revised"}, headers=auth_headers
    ).json["borrower_name"] == "Jo"
    returned = client.post(f"{path}/return", headers=auth_headers).json
    assert returned["is_borrowed"] is False
    assert returned["borrower_name"] is None
    response = client.delete(path, headers=auth_headers)
    assert (response.status_code, response.data) == (204, b"")
    assert client.get(path, headers=auth_headers).status_code == 404


@pytest.mark.parametrize("body", [[], {}, {**BOOK, "title": " "}, {**BOOK, "author": 1},
                                   {**BOOK, "published_year": True}, {**BOOK, "published_year": 1899},
                                   {**BOOK, "published_year": 10000}, {**BOOK, "title": "\ud800"}])
def test_invalid_input(client, auth_headers, body):
    response = client.post("/api/books", json=body, headers=auth_headers)
    assert response.status_code == 400
    assert response.json["error"]


def test_filter_and_seed(app, client):
    with app.app_context():
        seed(database())
        seed(database())

    login = client.post("/api/auth/login", json={"username": "librarian", "password": "library123"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json['token']}"}

    assert len(client.get("/api/books", headers=headers).json) == 10
    results = client.get("/api/books?search=hawking&category=science", headers=headers).json
    assert [book["title"] for book in results] == ["A Brief History of Time"]
    assert client.get("/api/books?search=hawking&category=history", headers=headers).json == []


def test_errors_and_cors(client, auth_headers):
    assert client.get("/api/books/9999999999999999999999", headers=auth_headers).status_code == 404
    assert client.post("/api/books", data="{", content_type="application/json", headers=auth_headers).json["error"]
    response = client.options("/api/books", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Authorization, Content-Type",
    })
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
