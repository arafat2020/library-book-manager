export function configureRoutes($routeProvider) {
  $routeProvider
    .when('/books', { template: '<book-catalogue></book-catalogue>' })
    .when('/books/new', { template: '<book-editor></book-editor>' })
    .when('/books/:id/edit', { template: '<book-editor></book-editor>' })
    .when('/books/:id/loans', { template: '<loan-history></loan-history>' })
    .when('/loans', { template: '<loan-history></loan-history>' })
    .otherwise({ redirectTo: '/books' });
}

configureRoutes.$inject = ['$routeProvider'];
