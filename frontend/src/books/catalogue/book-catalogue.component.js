import template from './book-catalogue.html?raw';

export const bookCatalogue = { template, controller: BookCatalogueController, controllerAs: 'vm' };

BookCatalogueController.$inject = ['BookService', '$q'];

function BookCatalogueController(books, $q) {
  const vm = this;
  let latestRequest = 0;

  vm.books = [];
  vm.filters = { search: '', category: '' };
  vm.$onInit = () => vm.load();

  vm.load = function (refreshCategories = false) {
    const requestId = ++latestRequest;
    const filters = { ...vm.filters };
    const results = books.list(filters);
    const needsCategories = refreshCategories || !vm.categories;
    const filtered = filters.search || filters.category;
    const catalogue = needsCategories ? (filtered ? books.list() : results) : vm.categories;
    vm.loading = true;
    vm.error = '';

    return $q.all({ results, catalogue }).then(({ results, catalogue }) => {
      if (requestId !== latestRequest) return;

      vm.books = results;
      if (needsCategories) {
        const categories = catalogue.map(book => book.category).filter(Boolean);
        vm.categories = [...new Set(categories)].sort((a, b) => a.localeCompare(b));
      }
      if (vm.filters.category && !vm.categories.includes(vm.filters.category)) {
        vm.filters.category = '';
        return vm.load();
      }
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
    return vm.load(true);
  };
}
