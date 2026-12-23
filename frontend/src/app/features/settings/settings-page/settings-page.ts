import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Auth } from '../../../core/services/auth';
import { PageHeader } from '../../../shared/components/page-header/page-header';

@Component({
  imports: [FormsModule, PageHeader],
  selector: 'app-settings-page',
  styleUrl: './settings-page.css',
  templateUrl: './settings-page.html',
})
export class SettingsPage implements OnInit {
  private readonly auth = inject(Auth);

  protected readonly fullName = signal('');
  protected readonly email = signal('');
  protected readonly currentPassword = signal('');
  protected readonly newPassword = signal('');
  protected readonly confirmPassword = signal('');
  protected readonly successMessage = signal('');
  protected readonly errorMessage = signal('');
  protected readonly passwordError = signal('');

  ngOnInit(): void {
    const user = this.auth.currentUser();
    this.fullName.set(user?.full_name ?? '');
    this.email.set(user?.email ?? '');
  }

  protected saveProfile(): void {
    this.errorMessage.set('');
    this.successMessage.set('');
    this.auth.updateProfile({
      full_name: this.fullName(),
      email: this.email(),
    }).subscribe({
      next: () => this.successMessage.set('Account profile updated successfully.'),
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Profile could not be updated.'),
    });
  }

  protected changePassword(): void {
    this.passwordError.set('');
    this.successMessage.set('');

    if (this.newPassword() !== this.confirmPassword()) {
      this.passwordError.set('New password and confirmation do not match.');
      return;
    }

    this.auth.changePassword({
      current_password: this.currentPassword(),
      new_password: this.newPassword(),
    }).subscribe({
      next: (response) => {
        this.successMessage.set(response.message);
        this.currentPassword.set('');
        this.newPassword.set('');
        this.confirmPassword.set('');
      },
      error: (error) => this.passwordError.set(error.error?.detail ?? 'Password could not be changed.'),
    });
  }

  protected dismissMessages(): void {
    this.successMessage.set('');
    this.errorMessage.set('');
    this.passwordError.set('');
  }
}
