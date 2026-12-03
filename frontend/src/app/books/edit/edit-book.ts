import { ChangeDetectionStrategy, Component, DestroyRef, inject, input, signal } from '@angular/core';
import { takeUntilDestroyed, toObservable } from '@angular/core/rxjs-interop';
import { Router, RouterLink } from '@angular/router';
import { catchError, finalize, map, of, switchMap } from 'rxjs';
import { Book, BookFields } from '../data/book';
import { apiError, BookApi } from '../data/book-api';
import { BookEditor } from '../editor/book-editor';

@Component({
  imports: [BookEditor, RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <section class="max-w-xl" aria-labelledby="edit-heading">
      <h1 id="edit-heading" class="mb-5 text-3xl font-bold tracking-tight">Edit book</h1>
      @if (loading()) {
        <p class="mb-4 text-sm text-stone-600" role="status">Loading book…</p>
      } @else if (book(); as currentBook) {
        <app-book-editor [book]="currentBook" [saving]="saving()" [error]="error()" (save)="update($event)" />
      } @else {
        <p class="error-message" role="alert">{{ error() }}</p>
        <a class="button button-secondary" routerLink="/books">Back to books</a>
      }
    </section>
  `,
})
export class EditBook {
  private readonly api = inject(BookApi);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);

  readonly id = input.required<string>();

  protected readonly book = signal<Book | null>(null);
  protected readonly loading = signal(true);
  protected readonly saving = signal(false);
  protected readonly error = signal('');

  constructor() {
    toObservable(this.id).pipe(
      switchMap(id => {
        this.loading.set(true);
        this.error.set('');
        const number = Number(id);
        if (!/^\d+$/.test(id) || !Number.isSafeInteger(number)) {
          return of({ book: null, error: 'Book not found' });
        }
        return this.api.get(number).pipe(
          map(book => ({ book, error: '' })),
          catchError(error => of({ book: null, error: apiError(error) })),
        );
      }),
      takeUntilDestroyed(),
    ).subscribe(({ book, error }) => {
      this.book.set(book);
      this.error.set(error);
      this.loading.set(false);
    });
  }

  protected update(fields: BookFields): void {
    const book = this.book();
    if (!book || this.saving()) return;
    this.error.set('');
    this.saving.set(true);
    this.api.edit(book.id, fields).pipe(
      takeUntilDestroyed(this.destroyRef),
      finalize(() => this.saving.set(false)),
    ).subscribe({
      next: () => void this.router.navigate(['/books']),
      error: error => this.error.set(apiError(error)),
    });
  }
}
