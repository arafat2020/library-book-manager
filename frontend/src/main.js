import 'angular/angular.js';
import 'angular-route/angular-route.js';
import 'bootstrap/dist/css/bootstrap.min.css';
import './style.css';

const app = window.angular.module('library', ['ngRoute']);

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
