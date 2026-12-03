import { ChangeDetectionStrategy, Component, effect, input, output } from '@angular/core';
import { FormControl, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { BookFields } from '../data/book';

@Component({
  selector: 'app-book-editor',
  imports: [ReactiveFormsModule, RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './book-editor.html',
})
export class BookEditor {
  readonly book = input<BookFields>();
  readonly saving = input(false);
  readonly error = input('');
  readonly save = output<BookFields>();

  protected readonly currentYear = new Date().getFullYear();
  protected readonly form = new FormGroup({
    title: new FormControl('', { nonNullable: true, validators: [Validators.required, Validators.pattern(/\S/)] }),
    author: new FormControl('', { nonNullable: true, validators: [Validators.required, Validators.pattern(/\S/)] }),
    category: new FormControl('', { nonNullable: true }),
    published_year: new FormControl<number | null>(null, [
      Validators.required,
      Validators.min(1900),
      Validators.max(this.currentYear),
      control => control.value === null || Number.isInteger(control.value) ? null : { integer: true },
    ]),
  });

  constructor() {
    effect(() => {
      const book = this.book();
      if (book) this.form.reset(book);
    });
  }

  protected invalid(field: keyof BookFields): boolean {
    const control = this.form.controls[field];
    return control.invalid && control.touched;
  }

  protected submit(): void {
    if (this.saving()) return;
    this.form.markAllAsTouched();
    if (this.form.invalid) return;

    const { title, author, category, published_year } = this.form.getRawValue();
    if (published_year === null) return;
    this.save.emit({
      title: title.trim(),
      author: author.trim(),
      category: category.trim(),
      published_year,
    });
  }
}
