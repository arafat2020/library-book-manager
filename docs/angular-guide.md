# Angular by feature

Use this guide while reading the frontend in your editor. See the [project walkthrough](working-on-the-project.md) for setup, exercises, and a complete borrow request.

## TypeScript and components

TypeScript is JavaScript with types checked during development and builds. [book.ts](../frontend/src/app/books/data/book.ts) defines `BookFields` for values sent by the create and edit forms. `Book` adds server-owned fields such as `id`, `created_at`, and the current loan status. If the API changes, check both the type and every screen that consumes it. A TypeScript interface describes the expected JSON shape at compile time. Flask still validates incoming data at runtime.

A component brings together a TypeScript class and a template. The class holds UI state and responds to events. The template uses that data to render HTML. Standalone components declare their dependencies in their own `imports` array. For example, [the catalogue](../frontend/src/app/books/catalogue/book-catalogue.ts) imports `RouterLink`, `ReactiveFormsModule`, and the book action component.

| Template syntax | Meaning in this project |
| --- | --- |
| `{{ book.title }}` | Display a value as text. |
| `[disabled]="working()"` | Set an HTML property from a value in the component. |
| `(click)="reload()"` | Call a component method when the user clicks. |
| `@if (error())` | Render a block only when the error signal contains a message. |
| `@for (book of books(); track book.id)` | Render each book and use its ID to keep the correct row when the list changes. |

## Bootstrapping and routes

[main.ts](../frontend/src/main.ts) starts the app and registers the router and HTTP client. The [app shell](../frontend/src/app/app.ts) renders the header and a `router-outlet`. Angular inserts the current page into that outlet.

| Browser URL | Component | What to change there |
| --- | --- | --- |
| `/books` | [BookCatalogue](../frontend/src/app/books/catalogue/book-catalogue.ts) | Search, filters, loading, results, and actions shown in each row |
| `/books/new` | [CreateBook](../frontend/src/app/books/create/create-book.ts) | What happens after submitting a new book |
| `/books/:id/edit` | [EditBook](../frontend/src/app/books/edit/edit-book.ts) | How an existing book loads and how edits are saved |

In [app.routes.ts](../frontend/src/app/app.routes.ts), `loadComponent` uses a dynamic import so Angular loads a page's code on demand. The edit route's `:id` is a URL parameter. Because the router enables `withComponentInputBinding()`, Angular supplies the parameter to the edit component's `id` input.

## Signals, inputs, and outputs

A signal is a value Angular can track. `loading()` reads it and `loading.set(false)` changes it. Use a signal for state that affects what the component displays. When a template reads one, Angular can update that part of the UI when the value changes. This matters with the project's `OnPush` components.

Use an `input()` to receive values from a parent. The catalogue passes its selected book and action to [BookAction](../frontend/src/app/books/actions/book-action.ts). Use an `output()` to tell the parent something happened. After a successful borrow, the action emits `completed`, and the catalogue refreshes its data. The shared editor uses the same pattern to emit form values to the create or edit page.

## Reactive forms

A `FormControl` holds a field's current value and validation state. A `FormGroup` groups controls for a whole form. In [BookEditor](../frontend/src/app/books/editor/book-editor.ts), the group contains title, author, category, and published year. The template connects inputs to controls with `formControlName`. The component marks fields as touched on submit so validation errors appear for missing or invalid values.

When changing a field, check its TypeScript type, template label and error text, client-side validators, and Flask validation. The frontend gives immediate feedback. The backend applies the rule to every request, including calls made outside the browser.

## HTTP and asynchronous work

Components use Angular's dependency injection to get `BookApi` with `inject(BookApi)`. The [service](../frontend/src/app/books/data/book-api.ts) is the place to change the API path or request shape. It uses `HttpClient` and returns RxJS observables. An HTTP observable sends its request when subscribed and emits the response or an error.

In the catalogue, `debounceTime(250)` waits for a pause in typing, and `switchMap` unsubscribes from the previous search when filters change. That keeps an earlier response from replacing newer results. `takeUntilDestroyed` ends subscriptions when the component is destroyed. `finalize` clears saving or working state when an operation completes, fails, or is unsubscribed.

## Styling

The templates use Tailwind utility classes such as `flex`, `gap-3`, and `sm:flex-row`. The `sm:` prefix applies the utility at the small breakpoint and above. [style.css](../frontend/src/style.css) defines shared button, field, and error styles using Tailwind's `@apply`. Change a template for styling specific to that page. Change the shared stylesheet when the change should apply to the whole app.
