# AngularJS by feature

This project uses AngularJS 1.8.3, ngRoute, and Vite. Start with the [project walkthrough](working-on-the-project.md) to run the app and follow a loan through the full stack.

## Modules, routing, and controllers

[index.html](../frontend/index.html) declares `ng-app="library"`. In [main.js](../frontend/src/main.js), the `library` module loads `ngRoute` and registers the routing configuration, components, and HTTP service. Vite bundles those JavaScript files and imports the HTML templates as strings.

The `ng-view` element displays the current route. ngRoute reads the hash part of the address, so the browser URL for the list is `/#!/books`. Each entry in [routes.js](../frontend/src/routes.js) renders a page component. The component keeps its JavaScript controller next to its HTML template. The `controllerAs: 'vm'` setting makes the controller available as `vm` inside that template.

| Route | Component | Template |
| --- | --- | --- |
| `/books` | [bookCatalogue](../frontend/src/books/catalogue/book-catalogue.component.js) | [book-catalogue.html](../frontend/src/books/catalogue/book-catalogue.html) |
| `/books/new` | [bookEditor](../frontend/src/books/editor/book-editor.component.js) | [book-editor.html](../frontend/src/books/editor/book-editor.html) |
| `/books/:id/edit` | [bookEditor](../frontend/src/books/editor/book-editor.component.js) | [book-editor.html](../frontend/src/books/editor/book-editor.html) |

The form controller reads `$routeParams.id` to recognize edit mode and load an existing book. Without the parameter, it starts with empty fields. Both modes use the same form template.

## Component inputs and callbacks

The [catalogue](../frontend/src/books/catalogue/book-catalogue.component.js) owns the book list and selected action. It passes the selection to [bookAction](../frontend/src/books/actions/book-action.component.js) through a one-way binding (`<`). The action component manages its own borrower field, request, and error message. It calls back to the catalogue through expression bindings (`&`) when the user cancels or the request succeeds. The catalogue then closes the action panel and refreshes the list after a successful operation.

## Templates and forms

| Syntax | What it does here |
| --- | --- |
| `{{book.title}}` | Renders a value as text. |
| `ng-model="vm.filters.search"` | Keeps the search input and controller value in sync. |
| `ng-if="vm.loading"` | Displays the loading message while a request is in progress. |
| `ng-repeat="book in vm.books track by book.id"` | Renders the catalogue rows using each book's ID. |
| `ng-click="vm.load(true)"` | Calls the controller method when the user clicks Retry. |
| `ng-submit="vm.save(bookForm)"` | Passes the AngularJS form to the save method on submit. |

AngularJS tracks form validity through properties such as `$invalid`, `$touched`, and `$submitted`. The editor uses them to decide when to show a field error. When changing a constraint, update both [the form](../frontend/src/books/editor/book-editor.html) and [Flask validation](../backend/routes/validation.py). The browser gives immediate feedback, while Flask applies the rule to every request.

## HTTP and asynchronous work

[BookService](../frontend/src/books/data/book.service.js) is the only place that calls `$http`. AngularJS injects dependencies by name using an explicit `$inject` property, such as `BookService.$inject = ['$http', '$q']`. Those explicit names let dependency injection work after Vite minifies the bundle.

HTTP calls return promises. Controllers use `.then()` for success, `.catch()` for errors, and `.finally()` to clear loading or saving state. The search input debounces changes with `ng-model-options`. The list controller also uses a request counter so a slow response from an earlier search cannot replace newer results.

## Styling

The templates use Tailwind utilities for spacing, colors, and responsive layouts. Utilities prefixed with `sm:` apply at the small breakpoint and above. [style.css](../frontend/src/style.css) defines shared button and field styles. Keep complete class names in template expressions such as `ng-class` so Tailwind can discover both variants when building CSS.
