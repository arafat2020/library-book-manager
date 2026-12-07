# Library Book Manager

Manage a library catalogue and track who has borrowed each book. The app supports title and author search, category filtering, book creation and editing, borrowing, returns, and deletion.

The frontend uses AngularJS 1.8.3 with ngRoute. Vite runs the development server and builds the frontend, and Tailwind CSS provides the styling.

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

Flask serves the API on port 5000. SQLAlchemy maps books, loans, and staff auth records to the SQLite database, which defaults to `backend/instance/library.sqlite3` and is created on startup. The seed script adds ten sample books and a demo staff account (`librarian` / `library123`), and can be rerun without duplicating them. Set `LIBRARY_DB` before seeding and starting Flask to use a different database file.

In a second terminal, start the Vite development server from the repository root.

```sh
cd frontend
npm ci
npm run dev
```

Open [the book catalogue](http://localhost:5173/#!/books) (you will be prompted to sign in at `#!/login`). Vite proxies `/api` to Flask. For deployment, serve `frontend/dist` and forward `/api` to Flask. If the API is hosted at a different origin, set `VITE_API_BASE_URL` to the API base URL, including `/api`, before building. Flask enables CORS for API routes.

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

- `frontend/src/main.js` registers the AngularJS module, HTTP auth interceptor, route guard, components, and services. `routes.js` maps URLs to page components.
- `frontend/src/auth` contains `AuthService`, the `authInterceptor`, the shared sign-in/registration page, and the auth-aware header.
- `frontend/src/books/catalogue` contains search, category filtering, sort order selection, page size and pagination controls, and the book list.
- `frontend/src/books/loans` contains the library-wide and per-book loan history views with search, status filtering, ordering, and pagination.
- `frontend/src/books/pagination` contains the shared pagination bar component.
- `frontend/src/books/editor` contains the shared add and edit form.
- `frontend/src/books/actions` contains borrow, return, and delete confirmations.
- `frontend/src/books/data/book.service.js` contains book and loan HTTP calls.
- `frontend/src/style.css` defines the Tailwind styles shared across screens.

## API

All `/api/books*`, `/api/loans*`, `/api/auth/me`, and `/api/auth/logout` endpoints require an `Authorization: Bearer <token>` header obtained from `/api/auth/login` or `/api/auth/register`.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/auth/register` | Register a staff account (`username`, `password`, optional `display_name`) and return `{ token, user }` |
| POST | `/api/auth/login` | Sign in with `username` and `password` and return `{ token, user }` |
| POST | `/api/auth/logout` | Revoke the current bearer token (`204 No Content`) |
| GET | `/api/auth/me` | Return the current authenticated `{ user }` |
| GET | `/api/books` | List paginated books (`items`, `total`, `page`, `per_page`, `total_pages`, `categories`), with optional `search`, `category`, `sort` (`title`, `author`, `published_year`, `created_at`, `status`), `order` (`asc`, `desc`), `page`, and `per_page` query parameters |
| POST | `/api/books` | Create a book |
| GET | `/api/books/<id>` | Read a book |
| PUT | `/api/books/<id>` | Update a book's details |
| DELETE | `/api/books/<id>` | Delete an available book |
| POST | `/api/books/<id>/borrow` | Borrow a book using a JSON object with `borrower_name` and record a loan |
| POST | `/api/books/<id>/return` | Return a borrowed book and stamp its loan return time |
| GET | `/api/loans` | List paginated loan history, with optional `book_id`, `search`, `status` (`all`, `borrowed`, `returned`), `order` (`desc`, `asc`), `page`, and `per_page` query parameters |
| GET | `/api/books/<id>/loans` | List paginated loan history for a specific book |

Create and update requests accept `title`, `author`, `category` (optional), and an integer `published_year` from 1900 through the current year. Errors return a JSON object with an `error` message. Successful deletion returns HTTP 204 with an empty body; past loan records for a deleted book are retained with `book_id` set to `null`. The loan and deletion endpoints use conditional SQLAlchemy statements to enforce availability in SQLite.

## AI use

Codex was used to read the assessment, plan and implement the Flask API and AngularJS frontend, write the seed data and tests, and prepare the project documentation.
