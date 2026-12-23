import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { Router } from '@angular/router';
import {
  Employee,
  EmployeeListParams,
  EmployeeStatus,
} from '../../../core/models/employee';
import { EmployeeService } from '../../../core/services/employee';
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
import { DepartmentService } from '../../../core/services/department';
import { Department } from '../../../core/models/department';

@Component({
  imports: [
    AlertMessage,
    DataTable,
    LoadingIndicator,
    PageHeader,
    Pagination,
    SearchFilterToolbar,
  ],
  selector: 'app-employees-page',
  styleUrl: './employees-page.css',
  templateUrl: './employees-page.html',
})
export class EmployeesPage implements OnInit {
  private readonly employeeService = inject(EmployeeService);
  private readonly router = inject(Router);
  private readonly departmentService = inject(DepartmentService);

  protected readonly pageSize = 10;
  protected readonly filterOptions: readonly FilterOption[] = [
    { value: 'active', label: 'Active' },
    { value: 'inactive', label: 'Inactive' },
  ];
  protected readonly columns: readonly TableColumn[] = [
    { key: 'employee_id', label: 'Employee ID', sortable: true },
    { key: 'name', label: 'Name', sortable: true },
    { key: 'department_id', label: 'Department', sortable: true },
    { key: 'designation', label: 'Designation', sortable: true },
    { key: 'status', label: 'Status' },
  ];

  protected readonly employees = signal<readonly Employee[]>([]);
  protected readonly totalItems = signal(0);
  protected readonly currentPage = signal(1);
  protected readonly searchQuery = signal('');
  protected readonly filterValue = signal('');
  protected readonly sortKey = signal('');
  protected readonly sortDirection = signal<SortDirection | null>(null);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');
  protected readonly noticeMessage = signal('');
  protected readonly departments = signal<readonly Department[]>([]);
  protected readonly departmentFilter = signal<number | ''>('');

  protected readonly employeeRows = computed<readonly TableRow[]>(() =>
    this.employees().map((employee) => ({
      id: employee.id,
      employee_id: employee.employee_id,
      name: `${employee.first_name} ${employee.last_name}`,
      department_id: employee.department_id,
      designation: employee.designation,
      status: employee.status,
    })),
  );

  ngOnInit(): void {
    this.loadEmployees();
    this.loadDepartments();
  }

  private loadDepartments(): void {
    this.departmentService
      .list({ page: 1, page_size: 100 })
      .subscribe({
        next: (response) => this.departments.set(response.items),
        error: () => this.departments.set([]),
      });
  }

  protected loadEmployees(): void {
    this.loading.set(true);
    this.errorMessage.set('');

    const params: EmployeeListParams = {
      page: this.currentPage(),
      page_size: this.pageSize,
    };

    if (this.searchQuery()) {
      params.search = this.searchQuery();
    }

    if (this.filterValue()) {
      params.status = this.filterValue() as EmployeeStatus;
    }

    if (this.departmentFilter()) {
      params.department_id = Number(this.departmentFilter());
    }

    if (this.sortKey() && this.sortDirection()) {
      params.sort_by = this.sortKey();
      params.sort_direction = this.sortDirection() ?? 'asc';
    }

    this.employeeService.list(params).subscribe({
      next: (response) => {
        this.employees.set(response.items);
        this.totalItems.set(response.total);
        this.loading.set(false);
      },
      error: () => {
        this.employees.set([]);
        this.totalItems.set(0);
        this.loading.set(false);
        this.errorMessage.set(
          'Employees could not be loaded. Please try again.',
        );
      },
    });
  }

  protected handleSearch(value: string): void {
    this.searchQuery.set(value);
    this.currentPage.set(1);
    this.loadEmployees();
  }

  protected handleFilter(value: string): void {
    this.filterValue.set(value);
    this.currentPage.set(1);
    this.loadEmployees();
  }

  protected clearFilters(): void {
    this.searchQuery.set('');
    this.filterValue.set('');
    this.departmentFilter.set('');
    this.currentPage.set(1);
    this.loadEmployees();
  }

  protected handleSort(change: SortChange): void {
    this.sortKey.set(change.key);
    this.sortDirection.set(change.direction);
    this.currentPage.set(1);
    this.loadEmployees();
  }

  protected handlePageChange(page: number): void {
    this.currentPage.set(page);
    this.loadEmployees();
  }

  protected handleDepartmentFilter(value: string): void {
    this.departmentFilter.set(value ? Number(value) : '');
    this.currentPage.set(1);
    this.loadEmployees();
  }

  protected handleRowSelection(row: TableRow): void {
    const employeeId = Number(row['id']);
    if (employeeId > 0) {
      void this.router.navigate(['/employees', employeeId]);
    }
  }

  protected handleAddEmployee(): void {
    void this.router.navigate(['/employees', 'new']);
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  protected dismissNotice(): void {
    this.noticeMessage.set('');
  }
}
