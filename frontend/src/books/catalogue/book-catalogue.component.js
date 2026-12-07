import template from './book-catalogue.html?raw';

export const bookCatalogue = { template, controller: BookCatalogueController, controllerAs: 'vm' };

const SORT_OPTIONS = [
  { id: 'title:asc', label: 'Title (A–Z)', sort: 'title', order: 'asc' },
  { id: 'title:desc', label: 'Title (Z–A)', sort: 'title', order: 'desc' },
  { id: 'author:asc', label: 'Author (A–Z)', sort: 'author', order: 'asc' },
  { id: 'author:desc', label: 'Author (Z–A)', sort: 'author', order: 'desc' },
  { id: 'published_year:desc', label: 'Year (Newest first)', sort: 'published_year', order: 'desc' },
  { id: 'published_year:asc', label: 'Year (Oldest first)', sort: 'published_year', order: 'asc' },
  { id: 'created_at:desc', label: 'Recently added', sort: 'created_at', order: 'desc' },
  { id: 'created_at:asc', label: 'Oldest added', sort: 'created_at', order: 'asc' },
  { id: 'status:asc', label: 'Available first', sort: 'status', order: 'asc' },
  { id: 'status:desc', label: 'Borrowed first', sort: 'status', order: 'desc' }
];

BookCatalogueController.$inject = ['BookService'];

function BookCatalogueController(books) {
  const vm = this;
  let latestRequest = 0;

  vm.books = [];
  vm.categories = [];
  vm.sortOptions = SORT_OPTIONS;
  vm.perPageOptions = [5, 10, 25, 50];
  vm.filters = { search: '', category: '', sortOption: 'title:asc', page: 1, per_page: 10 };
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
    const selectedSort = SORT_OPTIONS.find(opt => opt.id === vm.filters.sortOption) || SORT_OPTIONS[0];
    const params = {
      search: vm.filters.search,
      category: vm.filters.category,
      sort: selectedSort.sort,
      order: selectedSort.order,
      page: vm.filters.page,
      per_page: vm.filters.per_page
    };
    vm.loading = true;
    vm.error = '';

    return books.list(params).then(data => {
      if (requestId !== latestRequest) return;

      vm.categories = data.categories || [];
      if (vm.filters.category && !vm.categories.includes(vm.filters.category)) {
        vm.filters.category = '';
        vm.filters.page = 1;
        return vm.load();
      }
      if (data.total_pages > 0 && vm.filters.page > data.total_pages) {
        vm.filters.page = data.total_pages;
        return vm.load();
      }

      vm.books = data.items;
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

  vm.openAction = function (type, book) {
    vm.action = { type, book };
  };

  vm.closeAction = function () {
    vm.action = null;
  };

  vm.finishAction = function (message) {
    vm.closeAction();
    vm.notice = message;
    return vm.load();
  };
}
