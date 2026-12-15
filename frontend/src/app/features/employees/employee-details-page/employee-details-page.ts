import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Employee } from '../../../core/models/employee';
import { EmployeeService } from '../../../core/services/employee';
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
  selector: 'app-employee-details-page',
  styleUrl: './employee-details-page.css',
  templateUrl: './employee-details-page.html',
})
export class EmployeeDetailsPage implements OnInit {
  private readonly employeeService = inject(EmployeeService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);

  protected readonly employee = signal<Employee | null>(null);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');
  protected readonly confirmationOpen = signal(false);

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id > 0) {
      this.loadEmployee(id);
    } else {
      this.loading.set(false);
      this.errorMessage.set('Invalid employee ID.');
    }
  }

  protected edit(): void {
    const employee = this.employee();
    if (employee) {
      void this.router.navigate(['/employees', employee.id, 'edit']);
    }
  }

  protected openDeleteConfirmation(): void {
    this.confirmationOpen.set(true);
  }

  protected confirmDelete(): void {
    const employee = this.employee();
    if (!employee) {
      return;
    }

    this.employeeService.delete(employee.id).subscribe({
      next: () => {
        this.confirmationOpen.set(false);
        void this.router.navigate(['/employees']);
      },
      error: () => {
        this.confirmationOpen.set(false);
        this.errorMessage.set('Employee could not be deleted.');
      },
    });
  }

  protected cancelDelete(): void {
    this.confirmationOpen.set(false);
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  private loadEmployee(id: number): void {
    this.employeeService.getById(id).subscribe({
      next: (employee) => {
        this.employee.set(employee);
        this.loading.set(false);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set('Employee details could not be loaded.');
      },
    });
  }
}
