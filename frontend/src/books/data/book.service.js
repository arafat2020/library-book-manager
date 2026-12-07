export function BookService($http, $q) {
  const baseUrl = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '');

  function request(method, path = '', options = {}) {
    return $http({ method, url: baseUrl + path, ...options }).then(
      response => response.data,
      response => $q.reject(
        response.data?.error || 'The library server could not complete this request. Please try again.'
      )
    );
  }

  return {
    list: params => request('GET', '/books', { params }),
    get: id => request('GET', '/books/' + id),
    add: data => request('POST', '/books', { data }),
    edit: (id, data) => request('PUT', '/books/' + id, { data }),
    remove: id => request('DELETE', '/books/' + id),
    borrow: (id, name) => request('POST', '/books/' + id + '/borrow', { data: { borrower_name: name } }),
    returnBook: id => request('POST', '/books/' + id + '/return'),
    listLoans: params => request('GET', '/loans', { params }),
    bookLoans: (id, params) => request('GET', '/books/' + id + '/loans', { params })
  };
}

BookService.$inject = ['$http', '$q'];
