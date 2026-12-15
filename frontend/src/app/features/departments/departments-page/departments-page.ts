import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { Router } from '@angular/router';
import {
  Department,
  DepartmentListParams,
  DepartmentStatus,
} from '../../../core/models/department';
import { DepartmentService } from '../../../core/services/department';
import { AlertMessage } from '../../../shared/components/alert-message/alert-message';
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

@Component({
  imports: [
    AlertMessage,
    DataTable,
    LoadingIndicator,
    PageHeader,
    Pagination,
    SearchFilterToolbar,
  ],
  selector: 'app-departments-page',
  styleUrl: './departments-page.css',
  templateUrl: './departments-page.html',
})
export class DepartmentsPage implements OnInit {
  private readonly departmentService = inject(DepartmentService);
  private readonly router = inject(Router);

  protected readonly pageSize = 10;
  protected readonly filterOptions: readonly FilterOption[] = [
    { value: 'active', label: 'Active' },
    { value: 'inactive', label: 'Inactive' },
  ];
  protected readonly columns: readonly TableColumn[] = [
    { key: 'name', label: 'Department', sortable: true },
    { key: 'description', label: 'Description' },
    { key: 'head_employee_id', label: 'Department head' },
    { key: 'employee_count', label: 'Employees', sortable: true },
    { key: 'status', label: 'Status' },
  ];

  protected readonly departments = signal<readonly Department[]>([]);
  protected readonly totalItems = signal(0);
  protected readonly currentPage = signal(1);
  protected readonly searchQuery = signal('');
  protected readonly filterValue = signal('');
  protected readonly sortKey = signal('');
  protected readonly sortDirection = signal<SortDirection | null>(null);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');
  protected readonly noticeMessage = signal('');

  protected readonly departmentRows = computed<readonly TableRow[]>(() =>
    this.departments().map((department) => ({
      id: department.id,
      name: department.name,
      description: department.description ?? '',
      head_employee_id: department.head_employee_id ?? 'Not assigned',
      employee_count: department.employee_count,
      status: department.status,
    })),
  );

  ngOnInit(): void {
    this.loadDepartments();
  }

  protected loadDepartments(): void {
    this.loading.set(true);
    this.errorMessage.set('');

    const params: DepartmentListParams = {
      page: this.currentPage(),
      page_size: this.pageSize,
    };

    if (this.searchQuery()) {
      params.search = this.searchQuery();
    }

    if (this.filterValue()) {
      params.status = this.filterValue() as DepartmentStatus;
    }

    if (this.sortKey() && this.sortDirection()) {
      params.sort_by = this.sortKey() as DepartmentListParams['sort_by'];
      params.sort_direction = this.sortDirection() ?? 'asc';
    }

    this.departmentService.list(params).subscribe({
      next: (response) => {
        this.departments.set(response.items);
        this.totalItems.set(response.total);
        this.loading.set(false);
      },
      error: () => {
        this.departments.set([]);
        this.totalItems.set(0);
        this.loading.set(false);
        this.errorMessage.set(
          'Departments could not be loaded. Please try again.',
        );
      },
    });
  }

  protected handleSearch(value: string): void {
    this.searchQuery.set(value);
    this.currentPage.set(1);
    this.loadDepartments();
  }

  protected handleFilter(value: string): void {
    this.filterValue.set(value);
    this.currentPage.set(1);
    this.loadDepartments();
  }

  protected clearFilters(): void {
    this.searchQuery.set('');
    this.filterValue.set('');
    this.currentPage.set(1);
    this.loadDepartments();
  }

  protected handleSort(change: SortChange): void {
    this.sortKey.set(change.key);
    this.sortDirection.set(change.direction);
    this.currentPage.set(1);
    this.loadDepartments();
  }

  protected handlePageChange(page: number): void {
    this.currentPage.set(page);
    this.loadDepartments();
  }

  protected handleRowSelection(row: TableRow): void {
    const departmentId = Number(row['id']);
    if (departmentId > 0) {
      void this.router.navigate(['/departments', departmentId]);
    }
  }

  protected handleAddDepartment(): void {
    void this.router.navigate(['/departments', 'new']);
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  protected dismissNotice(): void {
    this.noticeMessage.set('');
  }
}
