export function configureRoutes($routeProvider) {
  $routeProvider
    .when('/login', { template: '<auth-page></auth-page>', public: true })
    .when('/register', { template: '<auth-page></auth-page>', public: true })
    .when('/books', { template: '<book-catalogue></book-catalogue>' })
    .when('/books/new', { template: '<book-editor></book-editor>' })
    .when('/books/:id/edit', { template: '<book-editor></book-editor>' })
    .when('/books/:id/loans', { template: '<loan-history></loan-history>' })
    .when('/loans', { template: '<loan-history></loan-history>' })
    .otherwise({ redirectTo: '/books' });
}

configureRoutes.$inject = ['$routeProvider'];

export function guardRoutes($rootScope, $location, auth) {
  if (auth.isAuthenticated()) {
    auth.fetchMe().catch(() => {});
  }

  $rootScope.$on('$routeChangeStart', (event, next) => {
    if (!next || !next.$$route || next.$$route.redirectTo) return;
    const isPublic = Boolean(next.$$route.public);
    const signedIn = auth.isAuthenticated();
    if (!isPublic && !signedIn) {
      event.preventDefault();
      $location.path('/login');
    } else if (isPublic && signedIn) {
      event.preventDefault();
      $location.path('/books');
    }
  });
}

guardRoutes.$inject = ['$rootScope', '$location', 'AuthService'];
