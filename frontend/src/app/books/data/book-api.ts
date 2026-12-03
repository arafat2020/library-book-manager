import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Book, BookFields, BookFilters } from './book';

@Injectable({ providedIn: 'root' })
export class BookApi {
  private readonly http = inject(HttpClient);
  private readonly url = '/api/books';

  list(filters?: BookFilters) {
    return this.http.get<Book[]>(this.url, { params: filters ? { ...filters } : {} });
  }

  get(id: number) {
    return this.http.get<Book>(`${this.url}/${id}`);
  }

  add(fields: BookFields) {
    return this.http.post<Book>(this.url, fields);
  }

  edit(id: number, fields: BookFields) {
    return this.http.put<Book>(`${this.url}/${id}`, fields);
  }

  remove(id: number) {
    return this.http.delete<void>(`${this.url}/${id}`);
  }

  borrow(id: number, name: string) {
    return this.http.post<Book>(`${this.url}/${id}/borrow`, { borrower_name: name });
  }

  returnBook(id: number) {
    return this.http.post<Book>(`${this.url}/${id}/return`, null);
  }
}

export function apiError(error: unknown): string {
  if (error instanceof HttpErrorResponse && typeof error.error?.error === 'string') {
    return error.error.error;
  }
  return 'The library server could not complete this request. Please try again.';
}
