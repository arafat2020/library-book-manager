import template from './loan-history.html?raw';

export const loanHistory = { template, controller: LoanHistoryController, controllerAs: 'vm' };

LoanHistoryController.$inject = ['BookService', '$routeParams'];

function LoanHistoryController(books, params) {
  const vm = this;
  let latestRequest = 0;

  vm.bookId = params.id || null;
  vm.book = null;
  vm.loans = [];
  vm.perPageOptions = [10, 25, 50];
  vm.filters = { search: '', status: 'all', order: 'desc', page: 1, per_page: 10 };
  vm.pagination = { total: 0, page: 1, per_page: 10, total_pages: 0 };

  vm.$onInit = () => vm.load();

  vm.onFilterChange = function () {
    vm.filters.page = 1;
    return vm.load();
  };

  vm.goToPage = function (page) {
    vm.filters.page = page;
    return vm.load();
  };

  vm.load = function () {
    const requestId = ++latestRequest;
    const queryParams = {
      search: vm.filters.search,
      status: vm.filters.status,
      order: vm.filters.order,
      page: vm.filters.page,
      per_page: vm.filters.per_page
    };
    vm.loading = true;
    vm.error = '';

    const request = vm.bookId
      ? books.bookLoans(vm.bookId, queryParams)
      : books.listLoans(queryParams);

    return request.then(data => {
      if (requestId !== latestRequest) return;

      if (data.book) {
        vm.book = data.book;
      }
      if (data.total_pages > 0 && vm.filters.page > data.total_pages) {
        vm.filters.page = data.total_pages;
        return vm.load();
      }

      vm.loans = data.items;
      vm.pagination = {
        total: data.total,
        page: data.page,
        per_page: data.per_page,
        total_pages: data.total_pages
      };
    }).catch(message => {
      if (requestId === latestRequest) vm.error = message;
    }).finally(() => {
      if (requestId === latestRequest) vm.loading = false;
    });
  };
}
