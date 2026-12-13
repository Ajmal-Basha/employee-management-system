import { Component, inject, signal } from '@angular/core';
import {
  Router,
  RouterLink,
  RouterLinkActive,
  RouterOutlet,
} from '@angular/router';
import { Auth } from '../../../core/services/auth';

@Component({
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  selector: 'app-admin-layout',
  styleUrl: './admin-layout.css',
  templateUrl: './admin-layout.html',
})
export class AdminLayout {
  private readonly auth = inject(Auth);
  private readonly router = inject(Router);
  protected readonly isSidebarOpen = signal(false);
  protected readonly logoutError = signal('');

  protected toggleSidebar(): void {
    this.isSidebarOpen.update((isOpen) => !isOpen);
  }

  protected closeSidebar(): void {
    this.isSidebarOpen.set(false);
  }

  protected logout(): void {
    this.logoutError.set('');
    this.auth.logoutFromServer().subscribe({
      next: () => {
        void this.router.navigate(['/login']);
      },
      error: () => {
        this.logoutError.set(
          'The server logout failed, but your local session was cleared.',
        );
        void this.router.navigate(['/login']);
      },
    });
  }
}
