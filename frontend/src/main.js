import 'angular/angular.js';
import 'angular-route/angular-route.js';
import './style.css';
import { configureRoutes } from './routes.js';
import { BookService } from './books/data/book.service.js';
import { bookCatalogue } from './books/catalogue/book-catalogue.component.js';
import { bookEditor } from './books/editor/book-editor.component.js';
import { bookAction } from './books/actions/book-action.component.js';
import { loanHistory } from './books/loans/loan-history.component.js';
import { paginationBar } from './books/pagination/pagination-bar.component.js';

window.angular.module('library', ['ngRoute'])
  .config(configureRoutes)
  .factory('BookService', BookService)
  .component('bookCatalogue', bookCatalogue)
  .component('bookEditor', bookEditor)
  .component('bookAction', bookAction)
  .component('loanHistory', loanHistory)
  .component('paginationBar', paginationBar);
