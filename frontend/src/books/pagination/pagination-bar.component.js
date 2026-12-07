import template from './pagination-bar.html?raw';

export const paginationBar = {
  template,
  controller: PaginationBarController,
  controllerAs: 'vm',
  bindings: {
    pagination: '<',
    itemLabel: '@',
    onPage: '&'
  }
};

function PaginationBarController() {
  const vm = this;

  vm.$onChanges = function () {
    const info = vm.pagination;
    if (!info || !info.total) {
      vm.summary = '';
      vm.pages = [];
      return;
    }

    const start = (info.page - 1) * info.per_page + 1;
    const end = Math.min(info.page * info.per_page, info.total);
    const label = vm.itemLabel || 'items';
    vm.summary = `Showing ${start}–${end} of ${info.total} ${label}`;
    vm.pages = buildPageList(info.page, info.total_pages);
  };

  vm.selectPage = function (page) {
    if (typeof page !== 'number' || !vm.pagination) return;
    if (page < 1 || page > vm.pagination.total_pages || page === vm.pagination.page) return;
    vm.onPage({ page });
  };
}

function buildPageList(current, total) {
  if (total <= 7) {
    return Array.from({ length: total }, (_, idx) => idx + 1);
  }
  const pages = [1];
  const start = Math.max(2, current - 1);
  const end = Math.min(total - 1, current + 1);

  if (start > 2) pages.push('…');
  for (let p = start; p <= end; p += 1) pages.push(p);
  if (end < total - 1) pages.push('…');
  pages.push(total);
  return pages;
}
