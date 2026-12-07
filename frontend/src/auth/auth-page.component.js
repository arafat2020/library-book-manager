import template from './auth-page.html?raw';

export const authPage = {
  template,
  controller: AuthPageController,
  controllerAs: 'vm'
};

AuthPageController.$inject = ['AuthService', '$location'];

function AuthPageController(auth, $location) {
  const vm = this;
  vm.isRegister = $location.path() === '/register';
  vm.credentials = { username: '', displayName: '', password: '' };
  vm.working = false;
  vm.error = '';

  vm.submit = function (form) {
    if (form.$invalid || vm.working) return;

    vm.working = true;
    vm.error = '';
    const { username, password, displayName } = vm.credentials;
    const operation = vm.isRegister
      ? auth.register(username, password, displayName)
      : auth.login(username, password);

    return operation.then(() => {
      $location.path('/books');
    }).catch(message => {
      vm.error = message;
    }).finally(() => {
      vm.working = false;
    });
  };
}
