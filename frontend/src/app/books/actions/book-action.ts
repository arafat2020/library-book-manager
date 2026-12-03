import { ChangeDetectionStrategy, Component, inject, input, output, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { Observable, finalize } from 'rxjs';
import { apiError, BookApi } from '../data/book-api';
import { Book } from '../data/book';

export type BookActionType = 'Borrow' | 'Return' | 'Delete';

@Component({
  selector: 'app-book-action',
  imports: [ReactiveFormsModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './book-action.html',
})
export class BookAction {
  private readonly api = inject(BookApi);

  readonly book = input.required<Book>();
  readonly action = input.required<BookActionType>();
  readonly completed = output<BookActionType>();
  readonly cancelled = output<void>();

  protected readonly borrower = new FormControl('', { nonNullable: true });
  protected readonly working = signal(false);
  protected readonly error = signal('');
  protected readonly nameMissing = signal(false);

  private readonly untilDestroyed = takeUntilDestroyed<unknown>();

  protected confirm(event: SubmitEvent): void {
    event.preventDefault();
    if (this.working()) return;

    const action = this.action();
    const id = this.book().id;
    const name = this.borrower.value.trim();
    this.nameMissing.set(action === 'Borrow' && !name);
    if (this.nameMissing()) return;

    const operations: Record<BookActionType, () => Observable<unknown>> = {
      Borrow: () => this.api.borrow(id, name),
      Return: () => this.api.returnBook(id),
      Delete: () => this.api.remove(id),
    };
    this.error.set('');
    this.working.set(true);
    operations[action]().pipe(
      this.untilDestroyed,
      finalize(() => this.working.set(false)),
    ).subscribe({
      next: () => this.completed.emit(action),
      error: error => this.error.set(apiError(error)),
    });
  }
}
