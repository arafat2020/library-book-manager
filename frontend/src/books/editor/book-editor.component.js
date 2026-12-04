import template from './book-editor.html?raw';

export const bookEditor = { template, controller: BookEditorController, controllerAs: 'vm' };

BookEditorController.$inject = ['BookService', '$routeParams', '$location'];

function BookEditorController(books, params, location) {
  const vm = this;
  vm.editing = Boolean(params.id);
  vm.currentYear = new Date().getFullYear();
  vm.book = { title: '', author: '', category: '', published_year: null };

  vm.$onInit = function () {
    if (!vm.editing) return;
    vm.loading = true;
    books.get(params.id).then(book => {
      vm.book = book;
    }).catch(message => {
      vm.loadError = message;
    }).finally(() => {
      vm.loading = false;
    });
  };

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
}
