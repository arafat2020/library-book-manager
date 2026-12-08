export function BookService($http, $q) {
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
    borrow: (id, borrower_id) => request('POST', '/' + id + '/borrow', { data: { borrower_id } }),
    returnBook: (id) => request('POST', '/' + id + '/return'),
    getMembers: () => request('GET', '/members'),
    addMember: data => request('POST', '/members', { data }),
  };
}

BookService.$inject = ['$http', '$q'];
