import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: 'books', loadComponent: () => import('./books/catalogue/book-catalogue').then(m => m.BookCatalogue) },
  { path: '**', redirectTo: 'books' },
];
