import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: 'books/new', loadComponent: () => import('./books/create/create-book').then(m => m.CreateBook) },
  { path: 'books/:id/edit', loadComponent: () => import('./books/edit/edit-book').then(m => m.EditBook) },
  { path: 'books', loadComponent: () => import('./books/catalogue/book-catalogue').then(m => m.BookCatalogue) },
  { path: '**', redirectTo: 'books' },
];
