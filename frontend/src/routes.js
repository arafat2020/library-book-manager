export function configureRoutes($routeProvider) {
  $routeProvider
    .when('/books', { template: '<book-catalogue></book-catalogue>' })
    .when('/books/new', { template: '<book-editor></book-editor>' })
    .when('/books/:id/edit', { template: '<book-editor></book-editor>' })
    .otherwise({ redirectTo: '/books' });
}

configureRoutes.$inject = ['$routeProvider'];
