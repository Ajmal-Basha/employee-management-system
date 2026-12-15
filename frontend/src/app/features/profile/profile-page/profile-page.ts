import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import {
  FormControl,
  FormGroup,
  ReactiveFormsModule,
  Validators,
} from '@angular/forms';
import { Employee } from '../../../core/models/employee';
import { EmployeeService } from '../../../core/services/employee';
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
  selector: 'app-profile-page',
  styleUrl: './profile-page.css',
  templateUrl: './profile-page.html',
})
export class ProfilePage implements OnInit {
  private readonly employeeService = inject(EmployeeService);

  protected readonly employee = signal<Employee | null>(null);
  protected readonly loading = signal(true);
  protected readonly saving = signal(false);
  protected readonly errorMessage = signal('');
  protected readonly successMessage = signal('');

  protected readonly form = new FormGroup({
    phone_number: new FormControl('', {
      nonNullable: true,
      validators: [
        Validators.required,
        Validators.pattern(/^\d{10}$/),
      ],
    }),
    date_of_birth: new FormControl<string | null>(null),
    address: new FormControl<string | null>(null),
    profile_photo_url: new FormControl<string | null>(null),
  });

  ngOnInit(): void {
    this.loadProfile();
  }

  protected loadProfile(): void {
    this.loading.set(true);
    this.errorMessage.set('');

    this.employeeService.getMyProfile().subscribe({
      next: (employee) => {
        this.employee.set(employee);
        this.form.patchValue({
          phone_number: employee.phone_number,
          date_of_birth: employee.date_of_birth,
          address: employee.address,
          profile_photo_url: employee.profile_photo_url,
        });
        this.loading.set(false);
      },
      error: (error: unknown) => {
        this.loading.set(false);
        if (
          error instanceof HttpErrorResponse
          && error.status === 404
        ) {
          this.errorMessage.set(
            'No employee profile is linked to this account.',
          );
          return;
        }

        this.errorMessage.set('Profile could not be loaded.');
      },
    });
  }

  protected save(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.saving.set(true);
    this.errorMessage.set('');
    this.successMessage.set('');

    this.employeeService.updateMyProfile(this.form.getRawValue()).subscribe({
      next: (employee) => {
        this.employee.set(employee);
        this.saving.set(false);
        this.successMessage.set('Profile updated successfully.');
      },
      error: () => {
        this.saving.set(false);
        this.errorMessage.set('Profile could not be updated.');
      },
    });
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  protected dismissSuccess(): void {
    this.successMessage.set('');
  }
}
