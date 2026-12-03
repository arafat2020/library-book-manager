# Library Book Manager

Manage a library catalogue and track who has borrowed each book. The app supports title and author search, category filtering, book creation and editing, borrowing, returns, and deletion.

## Requirements

- Python 3.10 or later and uv
- Node.js 22 and npm

## Install, seed, and run

In one terminal, start the API from the repository root.

```sh
cd backend
uv sync --locked
uv run --locked python seed.py
uv run --locked flask --app app run
```

Flask serves the API on port 5000. SQLAlchemy maps books to the SQLite database, which defaults to `backend/instance/library.sqlite3` and is created on startup. The seed script adds ten sample books and can be rerun without duplicating them. Set `LIBRARY_DB` before seeding and starting Flask to use a different database file.

In a second terminal, start Vite from the repository root.

```sh
cd frontend
npm ci
npm run dev
```

Open [the book catalogue](http://localhost:5173). Vite proxies `/api` to Flask. For a production build served separately, set `VITE_API_BASE_URL` to the API base URL, including `/api`, before building. Flask enables CORS on API routes.

## Run the tests and build

From the repository root, run these commands.

```sh
(cd backend && uv run --locked python -m pytest -q)
(cd frontend && npm run build)
```

To try the production bundle locally, keep Flask running and run `npm run preview` from `frontend`.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/books` | List books, with optional `search` and `category` query parameters |
| POST | `/api/books` | Create a book |
| GET | `/api/books/<id>` | Read a book |
| PUT | `/api/books/<id>` | Update a book's details |
| DELETE | `/api/books/<id>` | Delete an available book |
| POST | `/api/books/<id>/borrow` | Borrow a book using a JSON object with `borrower_name` |
| POST | `/api/books/<id>/return` | Return a borrowed book |

Create and update requests accept `title`, `author`, `category` (optional), and an integer `published_year` from 1900 through the current year. Errors return a JSON object with an `error` message. Successful deletion returns HTTP 204 with an empty body. The loan and deletion endpoints use conditional SQLAlchemy statements to enforce availability in SQLite.

## Possible improvements

For a larger catalogue, add paginated search and let librarians choose the sort order. Add loan history so staff can review past checkouts and returns.

## AI use

Codex was used to read the assessment, plan and implement the Flask API and AngularJS frontend, write the seed data and tests, and prepare this README.
