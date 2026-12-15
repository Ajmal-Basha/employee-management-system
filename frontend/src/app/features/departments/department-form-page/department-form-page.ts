import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import {
  FormControl,
  FormGroup,
  ReactiveFormsModule,
  Validators,
} from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import {
  DepartmentCreateRequest,
  DepartmentUpdateRequest,
} from '../../../core/models/department';
import { DepartmentService } from '../../../core/services/department';
import { AlertMessage } from '../../../shared/components/alert-message/alert-message';
import { FormFieldError } from '../../../shared/components/form-field-error/form-field-error';
import { LoadingIndicator } from '../../../shared/components/loading-indicator/loading-indicator';
import { PageHeader } from '../../../shared/components/page-header/page-header';

@Component({
  imports: [
    AlertMessage,
    FormFieldError,
    LoadingIndicator,
    PageHeader,
    ReactiveFormsModule,
  ],
  selector: 'app-department-form-page',
  styleUrl: './department-form-page.css',
  templateUrl: './department-form-page.html',
})
export class DepartmentFormPage implements OnInit {
  private readonly departmentService = inject(DepartmentService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);

  protected readonly isEdit = signal(false);
  protected readonly departmentId = signal<number | null>(null);
  protected readonly loading = signal(false);
  protected readonly submitting = signal(false);
  protected readonly errorMessage = signal('');

  protected readonly form = new FormGroup({
    name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(120)],
    }),
    description: new FormControl<string | null>(null),
    status: new FormControl('active', {
      nonNullable: true,
      validators: [Validators.required],
    }),
    head_employee_id: new FormControl<number | null>(null),
  });

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));

    if (id > 0) {
      this.isEdit.set(true);
      this.departmentId.set(id);
      this.loadDepartment(id);
    }
  }

  protected submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.submitting.set(true);
    this.errorMessage.set('');
    const raw = this.form.getRawValue();

    if (this.isEdit()) {
      const request: DepartmentUpdateRequest = {
        name: raw.name,
        description: raw.description,
        status: raw.status as DepartmentCreateRequest['status'],
        head_employee_id: raw.head_employee_id,
      };

      this.departmentService
        .update(this.departmentId() ?? 0, request)
        .subscribe({
          next: (department) => this.navigateToDepartment(department.id),
          error: (error: unknown) => this.handleSubmitError(error),
        });
      return;
    }

    const request: DepartmentCreateRequest = {
      name: raw.name,
      description: raw.description,
      status: raw.status as DepartmentCreateRequest['status'],
      head_employee_id: raw.head_employee_id,
    };

    this.departmentService.create(request).subscribe({
      next: (department) => this.navigateToDepartment(department.id),
      error: (error: unknown) => this.handleSubmitError(error),
    });
  }

  protected cancel(): void {
    const id = this.departmentId();
    void this.router.navigate(
      id === null ? ['/departments'] : ['/departments', id],
    );
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  private loadDepartment(id: number): void {
    this.loading.set(true);
    this.departmentService.getById(id).subscribe({
      next: (department) => {
        this.form.patchValue({
          name: department.name,
          description: department.description,
          status: department.status,
          head_employee_id: department.head_employee_id,
        });
        this.loading.set(false);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set('Department details could not be loaded.');
      },
    });
  }

  private navigateToDepartment(id: number): void {
    this.submitting.set(false);
    void this.router.navigate(['/departments', id]);
  }

  private handleSubmitError(error: unknown): void {
    this.submitting.set(false);

    if (error instanceof HttpErrorResponse) {
      if (error.status === 409) {
        this.errorMessage.set('A department with this name already exists.');
        return;
      }

      if (error.status === 404) {
        this.errorMessage.set('Department or department head was not found.');
        return;
      }

      if (error.status === 422) {
        this.errorMessage.set('Check the department fields and try again.');
        return;
      }
    }

    this.errorMessage.set(
      'Department could not be saved. Please try again.',
    );
  }
}
