import 'angular/angular.js';
import 'angular-route/angular-route.js';
import 'bootstrap/dist/css/bootstrap.min.css';
import './style.css';
import listTemplate from './list.html?raw';
import formTemplate from './form.html?raw';

const app = window.angular.module('library', ['ngRoute']);

app.config(['$routeProvider', function ($routeProvider) {
  $routeProvider
    .when('/books', { template: listTemplate, controller: 'ListController', controllerAs: 'vm' })
    .when('/books/new', { template: formTemplate, controller: 'FormController', controllerAs: 'vm' })
    .when('/books/:id/edit', { template: formTemplate, controller: 'FormController', controllerAs: 'vm' })
    .otherwise({ redirectTo: '/books' });
}]);

app.factory('BookService', ['$http', '$q', function ($http, $q) {
  const url = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '') + '/books';

  function request(method, path = '', options = {}) {
    return $http({ method, url: url + path, ...options }).then(
      response => response.data,
      response => $q.reject(
        response.data?.error || 'The library server could not complete this request. Please try again.'
      )
    );
  }

  return {
    list: params => request('GET', '', { params }),
    get: id => request('GET', '/' + id),
    add: data => request('POST', '', { data }),
    edit: (id, data) => request('PUT', '/' + id, { data }),
    remove: id => request('DELETE', '/' + id),
    borrow: (id, name) => request('POST', '/' + id + '/borrow', { data: { borrower_name: name } }),
    returnBook: id => request('POST', '/' + id + '/return')
  };
}]);

app.controller('ListController', ['BookService', '$q', function (books, $q) {
  const vm = this;
  let latestRequest = 0;

  vm.books = [];
  vm.filters = { search: '', category: '' };
  vm.error = '';
  vm.actionError = '';

  vm.load = function (refreshCategories = false) {
    const requestId = ++latestRequest;
    const filtered = Boolean(vm.filters.search || vm.filters.category);
    vm.loading = true;
    vm.error = '';

    const results = books.list({ ...vm.filters });
    const catalogue = refreshCategories && filtered ? books.list() : results;
    return $q.all([results, catalogue]).then(([matches, allBooks]) => {
      if (requestId === latestRequest) {
        vm.books = matches;
        if (refreshCategories) {
          vm.categories = [...new Set(allBooks.map(book => book.category).filter(Boolean))]
            .sort((a, b) => a.localeCompare(b));
          if (vm.filters.category && !vm.categories.includes(vm.filters.category)) {
            vm.filters.category = '';
            return vm.load();
          }
        }
      }
    }).catch(message => {
      if (requestId === latestRequest) vm.error = message;
    }).finally(() => {
      if (requestId === latestRequest) vm.loading = false;
    });
  };

  vm.openAction = function (action, book) {
    vm.action = { type: action, book, name: '' };
    vm.actionError = '';
  };

  vm.closeAction = function () {
    if (!vm.working) vm.action = null;
  };

  vm.confirm = function (form) {
    if (form.$invalid || vm.working) return;
    const { type, book, name } = vm.action;
    const actions = {
      Borrow: () => books.borrow(book.id, name),
      Return: () => books.returnBook(book.id),
      Delete: () => books.remove(book.id)
    };
    vm.working = true;
    vm.actionError = '';
    actions[type]().then(() => {
      vm.action = null;
      vm.notice = { Borrow: 'Book borrowed.', Return: 'Book returned.', Delete: 'Book deleted.' }[type];
      return vm.load(true);
    }).catch(message => {
      vm.actionError = message;
    }).finally(() => {
      vm.working = false;
    });
  };

  vm.load(true);
}]);

app.controller('FormController', ['BookService', '$routeParams', '$location', function (books, params, location) {
  const vm = this;
  vm.editing = Boolean(params.id);
  vm.currentYear = new Date().getFullYear();
  vm.book = { title: '', author: '', category: '', published_year: null };

  if (vm.editing) {
    vm.loading = true;
    books.get(params.id).then(book => {
      vm.book = book;
    }).catch(message => {
      vm.loadError = message;
    }).finally(() => {
      vm.loading = false;
    });
  }

  vm.save = function (form) {
    if (form.$invalid || vm.saving) return;
    const { title, author, category, published_year } = vm.book;
    const data = { title, author, category: category || '', published_year };
    vm.saving = true;
    vm.error = '';
    const operation = vm.editing ? books.edit(params.id, data) : books.add(data);
    operation.then(() => location.path('/books')).catch(message => {
      vm.error = message;
    }).finally(() => {
      vm.saving = false;
    });
  };
}]);
