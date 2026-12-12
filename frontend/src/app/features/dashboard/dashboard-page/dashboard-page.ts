import { Component, computed, signal } from '@angular/core';
import { AlertMessage } from '../../../shared/components/alert-message/alert-message';
import { ConfirmationDialog } from '../../../shared/components/confirmation-dialog/confirmation-dialog';
import {
  DataTable,
  SortChange,
  SortDirection,
  TableColumn,
  TableRow,
} from '../../../shared/components/data-table/data-table';
import { LoadingIndicator } from '../../../shared/components/loading-indicator/loading-indicator';
import { PageHeader } from '../../../shared/components/page-header/page-header';
import { Pagination } from '../../../shared/components/pagination/pagination';
import {
  FilterOption,
  SearchFilterToolbar,
} from '../../../shared/components/search-filter-toolbar/search-filter-toolbar';
import { StatusBadge } from '../../../shared/components/status-badge/status-badge';

@Component({
  imports: [
    AlertMessage,
    ConfirmationDialog,
    DataTable,
    LoadingIndicator,
    PageHeader,
    Pagination,
    SearchFilterToolbar,
    StatusBadge,
  ],
  selector: 'app-dashboard-page',
  styleUrl: './dashboard-page.css',
  templateUrl: './dashboard-page.html',
})
export class DashboardPage {
  protected readonly pageSize = 5;
  protected readonly filterOptions: readonly FilterOption[] = [
    { value: 'active', label: 'Active' },
    { value: 'inactive', label: 'Inactive' },
  ];
  protected readonly columns: readonly TableColumn[] = [
    { key: 'name', label: 'Employee', sortable: true },
    { key: 'department', label: 'Department', sortable: true },
    { key: 'status', label: 'Status' },
  ];

  private readonly allRows: readonly TableRow[] = [
    { name: 'Amina Khan', department: 'Engineering', status: 'Active' },
    { name: 'David Miller', department: 'Finance', status: 'Active' },
    { name: 'Priya Sharma', department: 'Human Resources', status: 'Inactive' },
    { name: 'Omar Hassan', department: 'Engineering', status: 'Active' },
    { name: 'Sophia Wilson', department: 'Marketing', status: 'Active' },
    { name: 'Noah Brown', department: 'Operations', status: 'Inactive' },
  ];

  protected readonly searchQuery = signal('');
  protected readonly filterValue = signal('');
  protected readonly sortKey = signal('');
  protected readonly sortDirection = signal<SortDirection | null>(null);
  protected readonly currentPage = signal(1);
  protected readonly loading = signal(false);
  protected readonly alertVisible = signal(true);
  protected readonly alertMessage = signal(
    'This preview demonstrates reusable Phase 3 components.',
  );
  protected readonly confirmationOpen = signal(false);

  private readonly filteredRows = computed(() => {
    const query = this.searchQuery().trim().toLowerCase();
    const filter = this.filterValue().toLowerCase();

    const rows = this.allRows.filter((row) => {
      const name = String(row['name'] ?? '').toLowerCase();
      const department = String(row['department'] ?? '').toLowerCase();
      const status = String(row['status'] ?? '').toLowerCase();
      const matchesSearch =
        query.length === 0 ||
        name.includes(query) ||
        department.includes(query);
      const matchesFilter = filter.length === 0 || status === filter;

      return matchesSearch && matchesFilter;
    });

    const key = this.sortKey();
    const direction = this.sortDirection();

    if (!key || !direction) {
      return rows;
    }

    return [...rows].sort((left, right) => {
      const leftValue = String(left[key] ?? '').toLowerCase();
      const rightValue = String(right[key] ?? '').toLowerCase();
      const comparison = leftValue.localeCompare(rightValue);

      return direction === 'asc' ? comparison : -comparison;
    });
  });

  protected readonly totalItems = computed(
    () => this.filteredRows().length,
  );

  protected readonly pageRows = computed(() => {
    const start = (this.currentPage() - 1) * this.pageSize;
    return this.filteredRows().slice(start, start + this.pageSize);
  });

  protected handleSearch(value: string): void {
    this.searchQuery.set(value);
    this.currentPage.set(1);
  }

  protected handleFilter(value: string): void {
    this.filterValue.set(value);
    this.currentPage.set(1);
  }

  protected clearFilters(): void {
    this.searchQuery.set('');
    this.filterValue.set('');
    this.currentPage.set(1);
  }

  protected handleSort(change: SortChange): void {
    this.sortKey.set(change.key);
    this.sortDirection.set(change.direction);
  }

  protected handlePageChange(page: number): void {
    this.currentPage.set(page);
  }

  protected toggleLoading(): void {
    this.loading.update((isLoading) => !isLoading);
  }

  protected handleRowSelection(row: TableRow): void {
    this.alertMessage.set(`Selected ${String(row['name'] ?? 'employee')}.`);
    this.alertVisible.set(true);
  }

  protected openConfirmation(): void {
    this.confirmationOpen.set(true);
  }

  protected confirmAction(): void {
    this.confirmationOpen.set(false);
    this.alertMessage.set('The confirmation action was accepted.');
    this.alertVisible.set(true);
  }

  protected cancelAction(): void {
    this.confirmationOpen.set(false);
  }

  protected dismissAlert(): void {
    this.alertVisible.set(false);
  }
}
