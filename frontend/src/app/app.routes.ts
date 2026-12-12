import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () =>
      import('./features/auth/login-page/login-page').then(
        (module) => module.LoginPage,
      ),
  },
  {
    path: '',
    loadComponent: () =>
      import('./shared/layout/admin-layout/admin-layout').then(
        (module) => module.AdminLayout,
      ),
    children: [
      {
        path: '',
        pathMatch: 'full',
        redirectTo: 'dashboard',
      },
      {
        path: 'dashboard',
        loadComponent: () =>
          import(
            './features/dashboard/dashboard-page/dashboard-page'
          ).then((module) => module.DashboardPage),
      },
      {
        path: 'employees',
        loadComponent: () =>
          import(
            './features/employees/employees-page/employees-page'
          ).then((module) => module.EmployeesPage),
      },
      {
        path: 'departments',
        loadComponent: () =>
          import(
            './features/departments/departments-page/departments-page'
          ).then((module) => module.DepartmentsPage),
      },
      {
        path: 'attendance',
        loadComponent: () =>
          import(
            './features/attendance/attendance-page/attendance-page'
          ).then((module) => module.AttendancePage),
      },
      {
        path: 'leaves',
        loadComponent: () =>
          import('./features/leaves/leaves-page/leaves-page').then(
            (module) => module.LeavesPage,
          ),
      },
      {
        path: 'reports',
        loadComponent: () =>
          import('./features/reports/reports-page/reports-page').then(
            (module) => module.ReportsPage,
          ),
      },
      {
        path: 'profile',
        loadComponent: () =>
          import('./features/profile/profile-page/profile-page').then(
            (module) => module.ProfilePage,
          ),
      },
      {
        path: 'settings',
        loadComponent: () =>
          import('./features/settings/settings-page/settings-page').then(
            (module) => module.SettingsPage,
          ),
      },
    ],
  },
  {
    path: '**',
    loadComponent: () =>
      import(
        './shared/components/not-found-page/not-found-page'
      ).then((module) => module.NotFoundPage),
  },
];
