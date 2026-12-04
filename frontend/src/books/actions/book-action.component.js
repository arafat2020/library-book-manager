import template from './book-action.html?raw';

export const bookAction = {
  template,
  controller: BookActionController,
  controllerAs: 'vm',
  bindings: { selection: '<', onCancel: '&', onComplete: '&' }
};

const successMessages = {
  Borrow: 'Book borrowed.',
  Return: 'Book returned.',
  Delete: 'Book deleted.'
};

BookActionController.$inject = ['BookService'];

function BookActionController(books) {
  const vm = this;
  vm.borrowerName = '';

  vm.confirm = function (form) {
    if (form.$invalid || vm.working) return;

    const { type, book } = vm.selection;
    const operations = {
      Borrow: () => books.borrow(book.id, vm.borrowerName),
      Return: () => books.returnBook(book.id),
      Delete: () => books.remove(book.id)
    };
    vm.working = true;
    vm.error = '';

    return operations[type]().then(() => {
      vm.onComplete({ message: successMessages[type] });
    }).catch(message => {
      vm.error = message;
    }).finally(() => {
      vm.working = false;
    });
  };
}
