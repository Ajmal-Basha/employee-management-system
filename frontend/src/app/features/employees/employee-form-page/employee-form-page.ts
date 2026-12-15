import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import {
  FormControl,
  FormGroup,
  ReactiveFormsModule,
  AbstractControl,
  ValidationErrors,
  ValidatorFn,
  Validators,
} from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import {
  EmployeeCreateRequest,
  EmployeeUpdateRequest,
} from '../../../core/models/employee';
import { EmployeeService } from '../../../core/services/employee';
import { AlertMessage } from '../../../shared/components/alert-message/alert-message';
import { FormFieldError } from '../../../shared/components/form-field-error/form-field-error';
import { LoadingIndicator } from '../../../shared/components/loading-indicator/loading-indicator';
import { PageHeader } from '../../../shared/components/page-header/page-header';

function birthDateBeforeJoiningValidator(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const birthDate = control.get('date_of_birth')?.value as
      | string
      | null;
    const joiningDate = control.get('joining_date')?.value as
      | string
      | null;

    if (
      birthDate
      && joiningDate
      && birthDate >= joiningDate
    ) {
      return { birthDateAfterJoining: true };
    }

    return null;
  };
}

@Component({
  imports: [
    AlertMessage,
    FormFieldError,
    LoadingIndicator,
    PageHeader,
    ReactiveFormsModule,
  ],
  selector: 'app-employee-form-page',
  styleUrl: './employee-form-page.css',
  templateUrl: './employee-form-page.html',
})
export class EmployeeFormPage implements OnInit {
  private readonly employeeService = inject(EmployeeService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);

  protected readonly isEdit = signal(false);
  protected readonly employeeId = signal<number | null>(null);
  protected readonly loading = signal(false);
  protected readonly submitting = signal(false);
  protected readonly errorMessage = signal('');

  protected readonly form = new FormGroup({
    employee_id: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(50)],
    }),
    user_id: new FormControl<number | null>(null),
    first_name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(80)],
    }),
    last_name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(80)],
    }),
    email: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.email],
    }),
    phone_number: new FormControl('', {
      nonNullable: true,
      validators: [
        Validators.required,
        Validators.pattern(/^\d{10}$/),
      ],
    }),
    gender: new FormControl('male', {
      nonNullable: true,
      validators: [Validators.required],
    }),
    date_of_birth: new FormControl<string | null>(null),
    address: new FormControl<string | null>(null),
    profile_photo_url: new FormControl<string | null>(null),
    department_id: new FormControl<number | null>(null, {
      validators: [Validators.required, Validators.min(1)],
    }),
    designation: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(120)],
    }),
    joining_date: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required],
    }),
    employment_type: new FormControl('full_time', {
      nonNullable: true,
      validators: [Validators.required],
    }),
    salary: new FormControl<number | null>(null, {
      validators: [Validators.required, Validators.min(0.01)],
    }),
    status: new FormControl('active', {
      nonNullable: true,
      validators: [Validators.required],
    }),
    reporting_manager_id: new FormControl<number | null>(null),
  }, {
    validators: [birthDateBeforeJoiningValidator()],
  });

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));

    if (id > 0) {
      this.isEdit.set(true);
      this.employeeId.set(id);
      this.form.controls.employee_id.disable();
      this.loadEmployee(id);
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
      const updateRequest: EmployeeUpdateRequest = {
        first_name: raw.first_name,
        last_name: raw.last_name,
        email: raw.email,
        phone_number: raw.phone_number,
        gender: raw.gender as EmployeeCreateRequest['gender'],
        date_of_birth: raw.date_of_birth || null,
        address: raw.address || null,
        profile_photo_url: raw.profile_photo_url || null,
        department_id: raw.department_id ?? undefined,
        designation: raw.designation,
        joining_date: raw.joining_date,
        employment_type:
          raw.employment_type as EmployeeCreateRequest['employment_type'],
        salary: raw.salary ?? undefined,
        status: raw.status as EmployeeCreateRequest['status'],
        reporting_manager_id: raw.reporting_manager_id,
      };

      this.employeeService
        .update(this.employeeId() ?? 0, updateRequest)
        .subscribe({
          next: (employee) => this.navigateToEmployee(employee.id),
          error: (error: unknown) => this.handleSubmitError(error),
        });
      return;
    }

    const createRequest: EmployeeCreateRequest = {
      employee_id: raw.employee_id,
      user_id: raw.user_id,
      first_name: raw.first_name,
      last_name: raw.last_name,
      email: raw.email,
      phone_number: raw.phone_number,
      gender: raw.gender as EmployeeCreateRequest['gender'],
      date_of_birth: raw.date_of_birth || null,
      address: raw.address || null,
      profile_photo_url: raw.profile_photo_url || null,
      department_id: raw.department_id ?? 0,
      designation: raw.designation,
      joining_date: raw.joining_date,
      employment_type:
        raw.employment_type as EmployeeCreateRequest['employment_type'],
      salary: raw.salary ?? 0,
      status: raw.status as EmployeeCreateRequest['status'],
      reporting_manager_id: raw.reporting_manager_id,
    };

    this.employeeService.create(createRequest).subscribe({
      next: (employee) => this.navigateToEmployee(employee.id),
      error: (error: unknown) => this.handleSubmitError(error),
    });
  }

  protected cancel(): void {
    const id = this.employeeId();
    void this.router.navigate(
      id === null ? ['/employees'] : ['/employees', id],
    );
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  private loadEmployee(id: number): void {
    this.loading.set(true);
    this.employeeService.getById(id).subscribe({
      next: (employee) => {
        this.form.patchValue({
          employee_id: employee.employee_id,
          user_id: employee.user_id,
          first_name: employee.first_name,
          last_name: employee.last_name,
          email: employee.email,
          phone_number: employee.phone_number,
          gender: employee.gender,
          date_of_birth: employee.date_of_birth,
          address: employee.address,
          profile_photo_url: employee.profile_photo_url,
          department_id: employee.department_id,
          designation: employee.designation,
          joining_date: employee.joining_date,
          employment_type: employee.employment_type,
          salary: employee.salary,
          status: employee.status,
          reporting_manager_id: employee.reporting_manager_id,
        });
        this.loading.set(false);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set('Employee details could not be loaded.');
      },
    });
  }

  private navigateToEmployee(id: number): void {
    this.submitting.set(false);
    void this.router.navigate(['/employees', id]);
  }

  private handleSubmitError(error: unknown): void {
    this.submitting.set(false);

    if (error instanceof HttpErrorResponse) {
      if (error.status === 409) {
        this.errorMessage.set(
          'An employee with this ID or email already exists.',
        );
        return;
      }

      if (error.status === 422) {
        this.errorMessage.set(
          'Check the employee fields. One or more values are invalid.',
        );
        return;
      }

      if (error.status === 404) {
        this.errorMessage.set('Employee not found.');
        return;
      }
    }

    this.errorMessage.set(
      'Employee could not be saved. Please try again.',
    );
  }
}
