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
    ("GET", "/api/loans"),
    ("GET", "/api/books/1/loans"),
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

    active_loans = client.get(f"{path}/loans", headers=auth_headers).json["items"]
    assert len(active_loans) == 1
    assert active_loans[0]["borrower_name"] == "Jo"
    assert active_loans[0]["book_title"] == "Kindred revised"
    assert active_loans[0]["status"] == "borrowed"
    assert active_loans[0]["returned_at"] is None

    returned = client.post(f"{path}/return", headers=auth_headers).json
    assert returned["is_borrowed"] is False
    assert returned["borrower_name"] is None

    returned_loans = client.get(f"{path}/loans", headers=auth_headers).json["items"]
    assert returned_loans[0]["status"] == "returned"
    assert returned_loans[0]["returned_at"] is not None

    response = client.delete(path, headers=auth_headers)
    assert (response.status_code, response.data) == (204, b"")
    assert client.get(path, headers=auth_headers).status_code == 404

    all_loans = client.get("/api/loans", headers=auth_headers).json["items"]
    assert len(all_loans) == 1
    assert all_loans[0]["book_id"] is None
    assert all_loans[0]["book_title"] == "Kindred revised"
    assert all_loans[0]["status"] == "returned"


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

    catalogue = client.get("/api/books", headers=headers).json
    assert catalogue["total"] == 10
    assert len(catalogue["items"]) == 10
    assert catalogue["categories"] == ["Fiction", "History", "Science"]

    results = client.get("/api/books?search=hawking&category=science", headers=headers).json
    assert [book["title"] for book in results["items"]] == ["A Brief History of Time"]
    assert results["total"] == 1
    assert results["categories"] == ["Fiction", "History", "Science"]

    empty = client.get("/api/books?search=hawking&category=history", headers=headers).json
    assert empty["items"] == []
    assert empty["total"] == 0
    assert empty["total_pages"] == 0


def test_pagination_and_sorting(app, client, auth_headers):
    with app.app_context():
        seed(database())

    page1 = client.get("/api/books?page=1&per_page=4&sort=title&order=asc", headers=auth_headers).json
    page2 = client.get("/api/books?page=2&per_page=4&sort=title&order=asc", headers=auth_headers).json
    page3 = client.get("/api/books?page=3&per_page=4&sort=title&order=asc", headers=auth_headers).json
    page4 = client.get("/api/books?page=4&per_page=4&sort=title&order=asc", headers=auth_headers).json

    assert page1["total"] == 10
    assert page1["total_pages"] == 3
    assert [len(p["items"]) for p in (page1, page2, page3, page4)] == [4, 4, 2, 0]

    all_asc = [b["title"] for b in page1["items"] + page2["items"] + page3["items"]]
    assert all_asc == sorted(all_asc, key=str.casefold)

    title_desc = client.get("/api/books?per_page=10&sort=title&order=desc", headers=auth_headers).json["items"]
    assert [b["title"] for b in title_desc] == list(reversed(all_asc))

    author_asc = client.get("/api/books?per_page=10&sort=author&order=asc", headers=auth_headers).json["items"]
    authors = [b["author"] for b in author_asc]
    assert authors == sorted(authors, key=str.casefold)

    year_desc = client.get("/api/books?per_page=10&sort=published_year&order=desc", headers=auth_headers).json["items"]
    assert year_desc[0]["published_year"] == 2015
    assert year_desc[-1]["published_year"] == 1937

    created_desc = client.get("/api/books?per_page=10&sort=created_at&order=desc", headers=auth_headers).json["items"]
    assert created_desc[0]["title"] == "The Silk Roads"
    assert created_desc[-1]["title"] == "A Brief History of Time"

    client.post(f"/api/books/{created_desc[0]['id']}/borrow", json={"borrower_name": "Asha"}, headers=auth_headers)
    borrowed_first = client.get("/api/books?per_page=10&sort=status&order=desc", headers=auth_headers).json["items"]
    assert borrowed_first[0]["is_borrowed"] is True
    assert borrowed_first[1]["is_borrowed"] is False


@pytest.mark.parametrize("query", [
    "page=0",
    "page=-1",
    "page=abc",
    "per_page=0",
    "per_page=101",
    "sort=unknown",
    "order=sideways",
])
def test_invalid_book_query_params(client, auth_headers, query):
    response = client.get(f"/api/books?{query}", headers=auth_headers)
    assert response.status_code == 400
    assert response.json["error"]


def test_loan_history_filtering_and_pagination(client, auth_headers):
    b1 = client.post("/api/books", json=BOOK, headers=auth_headers).json
    b2 = client.post("/api/books", json={
        "title": "Dune", "author": "Frank Herbert", "category": "Fiction", "published_year": 1965
    }, headers=auth_headers).json

    client.post(f"/api/books/{b1['id']}/borrow", json={"borrower_name": "Asha"}, headers=auth_headers)
    client.post(f"/api/books/{b1['id']}/return", headers=auth_headers)
    client.post(f"/api/books/{b1['id']}/borrow", json={"borrower_name": "Liam"}, headers=auth_headers)
    client.post(f"/api/books/{b2['id']}/borrow", json={"borrower_name": "Mina"}, headers=auth_headers)
    client.post(f"/api/books/{b2['id']}/return", headers=auth_headers)

    page1 = client.get("/api/loans?page=1&per_page=2&order=desc", headers=auth_headers).json
    page2 = client.get("/api/loans?page=2&per_page=2&order=desc", headers=auth_headers).json
    assert page1["total"] == 3
    assert page1["total_pages"] == 2
    assert [l["borrower_name"] for l in page1["items"]] == ["Mina", "Liam"]
    assert [l["borrower_name"] for l in page2["items"]] == ["Asha"]

    asc_loans = client.get("/api/loans?order=asc", headers=auth_headers).json["items"]
    assert [l["borrower_name"] for l in asc_loans] == ["Asha", "Liam", "Mina"]

    active = client.get("/api/loans?status=borrowed", headers=auth_headers).json
    assert active["total"] == 1
    assert active["items"][0]["borrower_name"] == "Liam"

    returned = client.get("/api/loans?status=returned", headers=auth_headers).json
    assert returned["total"] == 2

    search_borrower = client.get("/api/loans?search=asha", headers=auth_headers).json
    assert [l["borrower_name"] for l in search_borrower["items"]] == ["Asha"]

    search_book = client.get("/api/loans?search=herbert", headers=auth_headers).json
    assert [l["borrower_name"] for l in search_book["items"]] == ["Mina"]

    b1_history = client.get(f"/api/books/{b1['id']}/loans", headers=auth_headers).json
    assert b1_history["book"]["id"] == b1["id"]
    assert [l["borrower_name"] for l in b1_history["items"]] == ["Liam", "Asha"]

    assert client.get("/api/books/99999/loans", headers=auth_headers).status_code == 404


@pytest.mark.parametrize("query", [
    "page=0",
    "per_page=101",
    "status=overdue",
    "order=random",
    "book_id=abc",
])
def test_invalid_loan_query_params(client, auth_headers, query):
    response = client.get(f"/api/loans?{query}", headers=auth_headers)
    assert response.status_code == 400
    assert response.json["error"]


def test_errors_and_cors(client, auth_headers):
    assert client.get("/api/books/9999999999999999999999", headers=auth_headers).status_code == 404
    assert client.get("/api/books/9999999999999999999999/loans", headers=auth_headers).status_code == 404
    assert client.post("/api/books", data="{", content_type="application/json", headers=auth_headers).json["error"]
    response = client.options("/api/books", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Authorization, Content-Type",
    })
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
