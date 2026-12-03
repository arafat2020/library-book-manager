# Library Book Manager

Manage a library catalogue and track who has borrowed each book. The app supports title and author search, category filtering, book creation and editing, borrowing, returns, and deletion.

This implementation uses Angular 22 at the project owner's request. The original assessment specified AngularJS 1.8.

## Requirements

- Python 3.10 or later and uv
- Node.js 22.22.3 or later in the 22.x series and npm. Angular 22 also supports Node.js 24.15.0+ in the 24.x series and Node.js 26.x.

## Install, seed, and run

In one terminal, start the API from the repository root.

```sh
cd backend
uv sync --locked
uv run --locked python seed.py
uv run --locked flask --app app run
```

Flask serves the API on port 5000. SQLAlchemy maps books to the SQLite database, which defaults to `backend/instance/library.sqlite3` and is created on startup. The seed script adds ten sample books and can be rerun without duplicating them. Set `LIBRARY_DB` before seeding and starting Flask to use a different database file.

In a second terminal, start the Angular development server from the repository root.

```sh
cd frontend
npm ci
npm run dev
```

Open [the book catalogue](http://localhost:5173/books). Angular CLI uses Vite for the development server, which proxies `/api` to Flask. For deployment, serve `frontend/dist/library/browser` and route `/api` to Flask on the same origin. Configure a fallback to `index.html` for frontend routes so direct links like `/books/new` work.

## Run the tests and build

From the repository root, run these commands.

```sh
(cd backend && uv run --locked python -m pytest -q)
(cd frontend && npm run build)
```

To try the production bundle locally, keep Flask running and run `npm run preview` from `frontend`.

## Working on the project

New to Angular or Flask? Read the [contributor walkthrough](docs/working-on-the-project.md) to trace a request, understand the code, and make your first change.

## Frontend features

- `books/catalogue` handles the searchable and filterable list.
- `books/create` and `books/edit` are lazy-loaded pages that share the reactive form in `books/editor`.
- `books/actions` handles borrow, return, and delete confirmations.
- `books/data` contains the shared book types and HTTP service.

These folders live under `frontend/src/app`. The catalogue and forms are standalone Angular components.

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

Codex was used to read the assessment, plan and implement the Flask API and AngularJS frontend, write the seed data and tests, migrate the frontend to Angular 22, and prepare this README.
