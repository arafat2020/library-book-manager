# Working on Library Book Manager

Start here if you know some programming and are new to AngularJS or Flask. Use the [README](../README.md#install-seed-and-run) to start both servers and load ten sample books. Then open [the catalogue](http://localhost:5173/#!/books) and try adding, editing, and borrowing a book.

- [AngularJS by feature](angular-guide.md) explains how pages render, receive input, and call the API.
- [Flask and SQLAlchemy by request](flask-guide.md) explains how the API validates requests and stores books.

## How the pieces fit together

| Layer | What it does | Where to look |
| --- | --- | --- |
| AngularJS page | Renders the interface and handles clicks and form input | [AngularJS templates and controllers](../frontend/src/) |
| AngularJS HTTP client | Converts a UI action into an HTTP request | [BookService](../frontend/src/books/data/book.service.js) |
| Flask route | Matches the HTTP method and URL, validates request data, and chooses a response | [Route modules](../backend/routes/) |
| Python service | Executes the book operation using SQLAlchemy | [Service modules](../backend/services/) |
| ORM model and SQLite | Map a Python book to a row and store it on disk | [Book model](../backend/models/book.py) and [database setup](../backend/database.py) |

The browser runs AngularJS at port 5173. Vite forwards requests starting with `/api` to Flask on port 5000. Visiting `/#!/books/1/edit` loads an AngularJS page. The page then makes a separate `GET /api/books/1` request to load the book.

## Trace a borrow request

1. On the catalogue, click **Borrow**. The [catalogue template](../frontend/src/books/catalogue/book-catalogue.html) opens the action form for that book.
2. The action component checks that its form is valid. It calls `BookService.borrow(id, name)`, which sends `POST /api/books/<id>/borrow` with JSON such as `{"borrower_name":"Asha"}`.
3. The [Flask borrow route](../backend/routes/borrow_book.py) validates the JSON and passes the ID and name to the [borrow service](../backend/services/borrow_book.py).
4. The service updates the row only if the book is still available. A successful request returns the updated book. A second request for the same loan gets HTTP 409 and an error message.
5. On success, the action component calls back to the catalogue, which closes the form and refreshes the list. On failure, the action component displays the API error in the confirmation panel.

To see the requests in your browser, open developer tools, choose **Network**, filter to **Fetch/XHR**, and repeat the action. Inspect the method, URL, request body, status, and JSON response.

## Make your first change

**UI-only exercise.** Add a line of help text under the title input in [book-editor.html](../frontend/src/books/editor/book-editor.html). Verify it on both **Add book** and **Edit book** because they share the editor. Run the frontend build to check the bundle, and open both pages to verify the template in AngularJS.

**Full-stack exercise.** Add a 120-character limit to book titles. Put the authoritative rule in [Flask's book validation](../backend/routes/validation.py), which both create and edit use. Add the same limit with `ng-maxlength` and show a helpful message in [book-editor.html](../frontend/src/books/editor/book-editor.html). Add a pytest case for a rejected value and test both exactly 120 and 121 characters. Try an existing book with a longer title to see how the new rule affects editing. This exercise describes a possible change for practice.

From the repository root, run the checks for the areas you changed.

```sh
(cd backend && uv run --locked python -m pytest -q)
(cd frontend && npm run build)
```

## Find the source of a problem

| Symptom | Check first |
| --- | --- |
| `npm run dev` rejects your Node version | Run `node --version` and compare it with the [requirements](../README.md#requirements). |
| The AngularJS page loads, but the catalogue fails | Open `http://127.0.0.1:5000/api/books` directly. If Flask works, check the browser Network tab and [Vite proxy config](../frontend/vite.config.js). |
| The database appears empty | Confirm that Flask and the seed command use the same `LIBRARY_DB` value, or that both use the default. |
| The API responds with 400, 404, or 409 | Read the JSON `error`. Check input validation for 400, the ID or URL for 404, and loan status for 409. |
| The API response looks right, but the UI looks wrong | Check the matching template, its controller state, and the response handling in [BookService](../frontend/src/books/data/book.service.js). |
| A direct link works in development but fails on a hosted build | Check that the link uses `#!/books` for the AngularJS route and that the host forwards `/api` to Flask. |
