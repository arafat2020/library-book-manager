import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { catchError, debounceTime, forkJoin, map, merge, of, startWith, Subject, switchMap } from 'rxjs';
import { BookAction, BookActionType } from '../actions/book-action';
import { Book } from '../data/book';
import { apiError, BookApi } from '../data/book-api';

@Component({
  imports: [BookAction, ReactiveFormsModule, RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './book-catalogue.html',
})
export class BookCatalogue {
  private readonly api = inject(BookApi);
  private readonly refresh = new Subject<void>();
  private categoriesLoaded = false;

  protected readonly search = new FormControl('', { nonNullable: true });
  protected readonly category = new FormControl('', { nonNullable: true });
  protected readonly books = signal<Book[]>([]);
  protected readonly categories = signal<string[]>([]);
  protected readonly loading = signal(true);
  protected readonly error = signal('');
  protected readonly notice = signal('');
  protected readonly action = signal<{ type: BookActionType; id: number } | null>(null);

  constructor() {
    const filtersChanged = merge(
      this.search.valueChanges.pipe(debounceTime(250)),
      this.category.valueChanges,
    ).pipe(map(() => false));

    merge(filtersChanged, this.refresh.pipe(map(() => true))).pipe(
      startWith(true),
      switchMap(refresh => {
        const refreshCategories = refresh || !this.categoriesLoaded;
        this.loading.set(true);
        this.error.set('');
        const filters = { search: this.search.value.trim(), category: this.category.value };
        const results = this.api.list(filters);

        const request = refreshCategories
          ? forkJoin({
            books: results,
            catalogue: filters.search || filters.category ? this.api.list() : of(null),
          })
          : results.pipe(map(books => ({ books, catalogue: null })));

        return request.pipe(
          map(({ books, catalogue }) => ({
            books,
            categories: refreshCategories
              ? [...new Set((catalogue ?? books).map(book => book.category).filter(Boolean))]
                .sort((a, b) => a.localeCompare(b))
              : this.categories(),
            error: '',
          })),
          catchError(error => of({ books: [], categories: this.categories(), error: apiError(error) })),
        );
      }),
      takeUntilDestroyed(),
    ).subscribe(({ books, categories, error }) => {
      this.books.set(books);
      this.categories.set(categories);
      this.error.set(error);
      this.loading.set(false);
      if (!error) this.categoriesLoaded = true;
      const selected = this.action();
      if (selected && !books.some(book => book.id === selected.id)) this.action.set(null);
      if (!error && this.category.value && !categories.includes(this.category.value)) {
        this.category.setValue('');
      }
    });
  }

  protected reload(): void {
    this.refresh.next();
  }

  protected finishAction(action: BookActionType): void {
    this.action.set(null);
    this.notice.set({ Borrow: 'Book borrowed.', Return: 'Book returned.', Delete: 'Book deleted.' }[action]);
    this.reload();
  }
}
