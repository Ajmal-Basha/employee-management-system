import { Component, inject, OnDestroy, OnInit, signal } from '@angular/core';
import {
  NavigationEnd,
  Router,
  RouterLink,
  RouterLinkActive,
  RouterOutlet,
} from '@angular/router';
import { filter, Subscription } from 'rxjs';
import { Auth } from '../../../core/services/auth';
import { AuthUser } from '../../../core/models/auth';

@Component({
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  selector: 'app-admin-layout',
  styleUrl: './admin-layout.css',
  templateUrl: './admin-layout.html',
})
export class AdminLayout implements OnInit, OnDestroy {
  private readonly auth = inject(Auth);
  private readonly router = inject(Router);
  protected readonly isSidebarOpen = signal(false);
  protected readonly isSidebarCollapsed = signal(false);
  protected readonly logoutError = signal('');
  protected readonly breadcrumb = signal('Dashboard');
  private routerSubscription?: Subscription;

  ngOnInit(): void {
    this.updateBreadcrumb();
    this.routerSubscription = this.router.events
      .pipe(filter((event) => event instanceof NavigationEnd))
      .subscribe(() => this.updateBreadcrumb());
  }

  ngOnDestroy(): void {
    this.routerSubscription?.unsubscribe();
  }

  protected toggleSidebar(): void {
    this.isSidebarOpen.update((isOpen) => !isOpen);
  }

  protected closeSidebar(): void {
    this.isSidebarOpen.set(false);
  }

  protected toggleSidebarCollapse(): void {
    this.isSidebarCollapsed.update((collapsed) => !collapsed);
  }

  protected getInitials(): string {
    const name = this.getCurrentUser()?.full_name?.trim();
    if (!name) {
      return 'U';
    }

    return name
      .split(/\s+/)
      .slice(0, 2)
      .map((part) => part.charAt(0).toUpperCase())
      .join('');
  }

  protected getRoleLabel(): string {
    const role = this.getCurrentUser()?.role;
    if (role === 'hr') return 'Human Resources';
    if (role === 'employee') return 'Employee';
    return 'Administrator';
  }

  protected getCurrentUser(): AuthUser | null {
    const authWithSignal = this.auth as Auth & {
      currentUser?: () => AuthUser | null;
    };
    return typeof authWithSignal.currentUser === 'function'
      ? authWithSignal.currentUser()
      : null;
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

  private updateBreadcrumb(): void {
    const segment = this.router.url.split('/').filter(Boolean)[0] ?? 'dashboard';
    const labels: Record<string, string> = {
      dashboard: 'Dashboard',
      employees: 'Employees',
      departments: 'Departments',
      attendance: 'Attendance',
      leaves: 'Leave Management',
      reports: 'Reports',
      profile: 'My Profile',
      settings: 'Settings',
    };
    this.breadcrumb.set(labels[segment] ?? 'Dashboard');
  }
}
