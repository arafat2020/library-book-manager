import { ChangeDetectionStrategy, Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { Router } from '@angular/router';
import { finalize } from 'rxjs';
import { apiError, BookApi } from '../data/book-api';
import { BookFields } from '../data/book';
import { BookEditor } from '../editor/book-editor';

@Component({
  imports: [BookEditor],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <section class="max-w-xl" aria-labelledby="create-heading">
      <h1 id="create-heading" class="mb-5 text-3xl font-bold tracking-tight">Add book</h1>
      <app-book-editor [saving]="saving()" [error]="error()" (save)="create($event)" />
    </section>
  `,
})
export class CreateBook {
  private readonly api = inject(BookApi);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);

  protected readonly saving = signal(false);
  protected readonly error = signal('');

  protected create(fields: BookFields): void {
    if (this.saving()) return;
    this.error.set('');
    this.saving.set(true);
    this.api.add(fields).pipe(
      takeUntilDestroyed(this.destroyRef),
      finalize(() => this.saving.set(false)),
    ).subscribe({
      next: () => void this.router.navigate(['/books']),
      error: error => this.error.set(apiError(error)),
    });
  }
}
