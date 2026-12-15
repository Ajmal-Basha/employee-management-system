import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Department } from '../../../core/models/department';
import { Employee } from '../../../core/models/employee';
import { DepartmentService } from '../../../core/services/department';
import { AlertMessage } from '../../../shared/components/alert-message/alert-message';
import { ConfirmationDialog } from '../../../shared/components/confirmation-dialog/confirmation-dialog';
import { LoadingIndicator } from '../../../shared/components/loading-indicator/loading-indicator';
import { PageHeader } from '../../../shared/components/page-header/page-header';
import { StatusBadge } from '../../../shared/components/status-badge/status-badge';

@Component({
  imports: [
    AlertMessage,
    ConfirmationDialog,
    LoadingIndicator,
    PageHeader,
    StatusBadge,
  ],
  selector: 'app-department-details-page',
  styleUrl: './department-details-page.css',
  templateUrl: './department-details-page.html',
})
export class DepartmentDetailsPage implements OnInit {
  private readonly departmentService = inject(DepartmentService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);

  protected readonly department = signal<Department | null>(null);
  protected readonly employees = signal<readonly Employee[]>([]);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');
  protected readonly confirmationOpen = signal(false);

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id > 0) {
      this.loadDepartment(id);
    } else {
      this.loading.set(false);
      this.errorMessage.set('Invalid department ID.');
    }
  }

  protected edit(): void {
    const department = this.department();
    if (department) {
      void this.router.navigate(['/departments', department.id, 'edit']);
    }
  }

  protected openDeleteConfirmation(): void {
    this.confirmationOpen.set(true);
  }

  protected confirmDelete(): void {
    const department = this.department();
    if (!department) {
      return;
    }

    this.departmentService.delete(department.id).subscribe({
      next: () => {
        this.confirmationOpen.set(false);
        void this.router.navigate(['/departments']);
      },
      error: (error: unknown) => {
        this.confirmationOpen.set(false);
        if (
          error instanceof HttpErrorResponse
          && error.status === 409
        ) {
          this.errorMessage.set(
            'This department has assigned employees and cannot be deleted.',
          );
          return;
        }

        this.errorMessage.set('Department could not be deleted.');
      },
    });
  }

  protected cancelDelete(): void {
    this.confirmationOpen.set(false);
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  private loadDepartment(id: number): void {
    this.departmentService.getById(id).subscribe({
      next: (department) => {
        this.department.set(department);
        this.loadEmployees(id);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set('Department details could not be loaded.');
      },
    });
  }

  private loadEmployees(id: number): void {
    this.departmentService.getEmployees(id).subscribe({
      next: (employees) => {
        this.employees.set(employees);
        this.loading.set(false);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set(
          'Department employees could not be loaded.',
        );
      },
    });
  }
}
