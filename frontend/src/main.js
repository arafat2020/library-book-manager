import 'angular/angular.js';
import 'angular-route/angular-route.js';
import './style.css';
import { configureRoutes, guardRoutes } from './routes.js';
import { AuthService, authInterceptor } from './auth/auth.service.js';
import { authPage } from './auth/auth-page.component.js';
import { appHeader } from './auth/app-header.component.js';
import { BookService } from './books/data/book.service.js';
import { bookCatalogue } from './books/catalogue/book-catalogue.component.js';
import { bookEditor } from './books/editor/book-editor.component.js';
import { bookAction } from './books/actions/book-action.component.js';
import { loanHistory } from './books/loans/loan-history.component.js';
import { paginationBar } from './books/pagination/pagination-bar.component.js';

window.angular.module('library', ['ngRoute'])
  .factory('authInterceptor', authInterceptor)
  .config(['$httpProvider', $httpProvider => {
    $httpProvider.interceptors.push('authInterceptor');
  }])
  .config(configureRoutes)
  .run(guardRoutes)
  .factory('AuthService', AuthService)
  .factory('BookService', BookService)
  .component('appHeader', appHeader)
  .component('authPage', authPage)
  .component('bookCatalogue', bookCatalogue)
  .component('bookEditor', bookEditor)
  .component('bookAction', bookAction)
  .component('loanHistory', loanHistory)
  .component('paginationBar', paginationBar);
