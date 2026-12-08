import template from './book.service.html';

export const borrowBook = { template, controller: BorrowBookController, controllerAs: 'vm' };

BorrowBookController.$inject = ['BookService', '$q'];

function BorrowBookController(books, $q) {
  const vm = this;
    vm.$onInit = () => {
        vm.loadMembers();
    };

    vm.loadMembers = function () {
        vm.loadingMembers = true;
        vm.errorMembers = '';
        return books.getMembers().then(members => {
            vm.members = members;
        }).catch(message => {
            vm.errorMembers = message;
        }).finally(() => {
            vm.loadingMembers = false;
        });
    }   
     vm.borrowBook = function () {
        vm.loadingBorrow = true;
        vm.errorBorrow = '';
        return books.borrow(vm.book.id, vm.selectedMemberId).then(() => {
            vm.notice = `Book "${vm.book.title}" has been borrowed by member ID ${vm.selectedMemberId}.`;
            vm.closeAction();
        }).catch(message => {
            vm.errorBorrow = message;
        }).finally(() => {
            vm.loadingBorrow = false;
        });
    }