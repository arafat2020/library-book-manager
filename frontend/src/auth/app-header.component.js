import template from './app-header.html?raw';

export const appHeader = {
  template,
  controller: AppHeaderController,
  controllerAs: 'vm'
};

AppHeaderController.$inject = ['AuthService', '$location'];

function AppHeaderController(auth, $location) {
  const vm = this;
  vm.loggingOut = false;

  vm.isAuthenticated = () => auth.isAuthenticated();
  vm.user = () => auth.getUser();

  vm.logout = function () {
    if (vm.loggingOut) return;
    vm.loggingOut = true;
    return auth.logout().finally(() => {
      vm.loggingOut = false;
      $location.path('/login');
    });
  };
}
