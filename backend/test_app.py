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

    active_loans = client.get(f"{path}/loans").json["items"]
    assert len(active_loans) == 1
    assert active_loans[0]["borrower_name"] == "Jo"
    assert active_loans[0]["book_title"] == "Kindred revised"
    assert active_loans[0]["status"] == "borrowed"
    assert active_loans[0]["returned_at"] is None

    returned = client.post(f"{path}/return").json
    assert returned["is_borrowed"] is False
    assert returned["borrower_name"] is None

    returned_loans = client.get(f"{path}/loans").json["items"]
    assert returned_loans[0]["status"] == "returned"
    assert returned_loans[0]["returned_at"] is not None

    response = client.delete(path)
    assert (response.status_code, response.data) == (204, b"")
    assert client.get(path).status_code == 404

    all_loans = client.get("/api/loans").json["items"]
    assert len(all_loans) == 1
    assert all_loans[0]["book_id"] is None
    assert all_loans[0]["book_title"] == "Kindred revised"
    assert all_loans[0]["status"] == "returned"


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
    catalogue = client.get("/api/books").json
    assert catalogue["total"] == 10
    assert len(catalogue["items"]) == 10
    assert catalogue["categories"] == ["Fiction", "History", "Science"]

    results = client.get("/api/books?search=hawking&category=science").json
    assert [book["title"] for book in results["items"]] == ["A Brief History of Time"]
    assert results["total"] == 1
    assert results["categories"] == ["Fiction", "History", "Science"]

    empty = client.get("/api/books?search=hawking&category=history").json
    assert empty["items"] == []
    assert empty["total"] == 0
    assert empty["total_pages"] == 0


def test_pagination_and_sorting(app, client):
    with app.app_context():
        seed(database())

    page1 = client.get("/api/books?page=1&per_page=4&sort=title&order=asc").json
    page2 = client.get("/api/books?page=2&per_page=4&sort=title&order=asc").json
    page3 = client.get("/api/books?page=3&per_page=4&sort=title&order=asc").json
    page4 = client.get("/api/books?page=4&per_page=4&sort=title&order=asc").json

    assert page1["total"] == 10
    assert page1["total_pages"] == 3
    assert [len(p["items"]) for p in (page1, page2, page3, page4)] == [4, 4, 2, 0]

    all_asc = [b["title"] for b in page1["items"] + page2["items"] + page3["items"]]
    assert all_asc == sorted(all_asc, key=str.casefold)

    title_desc = client.get("/api/books?per_page=10&sort=title&order=desc").json["items"]
    assert [b["title"] for b in title_desc] == list(reversed(all_asc))

    author_asc = client.get("/api/books?per_page=10&sort=author&order=asc").json["items"]
    authors = [b["author"] for b in author_asc]
    assert authors == sorted(authors, key=str.casefold)

    year_desc = client.get("/api/books?per_page=10&sort=published_year&order=desc").json["items"]
    assert year_desc[0]["published_year"] == 2015
    assert year_desc[-1]["published_year"] == 1937

    created_desc = client.get("/api/books?per_page=10&sort=created_at&order=desc").json["items"]
    assert created_desc[0]["title"] == "The Silk Roads"
    assert created_desc[-1]["title"] == "A Brief History of Time"

    client.post(f"/api/books/{created_desc[0]['id']}/borrow", json={"borrower_name": "Asha"})
    borrowed_first = client.get("/api/books?per_page=10&sort=status&order=desc").json["items"]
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
def test_invalid_book_query_params(client, query):
    response = client.get(f"/api/books?{query}")
    assert response.status_code == 400
    assert response.json["error"]


def test_loan_history_filtering_and_pagination(client):
    b1 = client.post("/api/books", json=BOOK).json
    b2 = client.post("/api/books", json={
        "title": "Dune", "author": "Frank Herbert", "category": "Fiction", "published_year": 1965
    }).json

    client.post(f"/api/books/{b1['id']}/borrow", json={"borrower_name": "Asha"})
    client.post(f"/api/books/{b1['id']}/return")
    client.post(f"/api/books/{b1['id']}/borrow", json={"borrower_name": "Liam"})
    client.post(f"/api/books/{b2['id']}/borrow", json={"borrower_name": "Mina"})
    client.post(f"/api/books/{b2['id']}/return")

    page1 = client.get("/api/loans?page=1&per_page=2&order=desc").json
    page2 = client.get("/api/loans?page=2&per_page=2&order=desc").json
    assert page1["total"] == 3
    assert page1["total_pages"] == 2
    assert [l["borrower_name"] for l in page1["items"]] == ["Mina", "Liam"]
    assert [l["borrower_name"] for l in page2["items"]] == ["Asha"]

    asc_loans = client.get("/api/loans?order=asc").json["items"]
    assert [l["borrower_name"] for l in asc_loans] == ["Asha", "Liam", "Mina"]

    active = client.get("/api/loans?status=borrowed").json
    assert active["total"] == 1
    assert active["items"][0]["borrower_name"] == "Liam"

    returned = client.get("/api/loans?status=returned").json
    assert returned["total"] == 2

    search_borrower = client.get("/api/loans?search=asha").json
    assert [l["borrower_name"] for l in search_borrower["items"]] == ["Asha"]

    search_book = client.get("/api/loans?search=herbert").json
    assert [l["borrower_name"] for l in search_book["items"]] == ["Mina"]

    b1_history = client.get(f"/api/books/{b1['id']}/loans").json
    assert b1_history["book"]["id"] == b1["id"]
    assert [l["borrower_name"] for l in b1_history["items"]] == ["Liam", "Asha"]

    assert client.get("/api/books/99999/loans").status_code == 404


@pytest.mark.parametrize("query", [
    "page=0",
    "per_page=101",
    "status=overdue",
    "order=random",
    "book_id=abc",
])
def test_invalid_loan_query_params(client, query):
    response = client.get(f"/api/loans?{query}")
    assert response.status_code == 400
    assert response.json["error"]


def test_errors_and_cors(client):
    assert client.get("/api/books/9999999999999999999999").status_code == 404
    assert client.get("/api/books/9999999999999999999999/loans").status_code == 404
    assert client.post("/api/books", data="{", content_type="application/json").json["error"]
    response = client.options("/api/books", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST",
    })
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
