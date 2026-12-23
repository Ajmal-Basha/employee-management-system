import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth-guard';
import { roleGuard } from './core/guards/role-guard';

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
    canActivate: [authGuard],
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
        canActivate: [roleGuard],
        data: { roles: ['admin', 'hr'], fallbackRoute: '/attendance' },
        loadComponent: () =>
          import(
            './features/dashboard/dashboard-page/dashboard-page'
          ).then((module) => module.DashboardPage),
      },
      {
        path: 'employees',
        canActivate: [roleGuard],
        data: { roles: ['admin', 'hr'] },
        children: [
          {
            path: '',
            loadComponent: () =>
              import(
                './features/employees/employees-page/employees-page'
              ).then((module) => module.EmployeesPage),
          },
          {
            path: 'new',
            loadComponent: () =>
              import(
                './features/employees/employee-form-page/employee-form-page'
              ).then((module) => module.EmployeeFormPage),
          },
          {
            path: ':id/edit',
            loadComponent: () =>
              import(
                './features/employees/employee-form-page/employee-form-page'
              ).then((module) => module.EmployeeFormPage),
          },
          {
            path: ':id',
            loadComponent: () =>
              import(
                './features/employees/employee-details-page/employee-details-page'
              ).then((module) => module.EmployeeDetailsPage),
          },
        ],
      },
      {
        path: 'departments',
        canActivate: [roleGuard],
        data: { roles: ['admin', 'hr'] },
        children: [
          {
            path: '',
            loadComponent: () =>
              import(
                './features/departments/departments-page/departments-page'
              ).then((module) => module.DepartmentsPage),
          },
          {
            path: 'new',
            loadComponent: () =>
              import(
                './features/departments/department-form-page/department-form-page'
              ).then((module) => module.DepartmentFormPage),
          },
          {
            path: ':id/edit',
            loadComponent: () =>
              import(
                './features/departments/department-form-page/department-form-page'
              ).then((module) => module.DepartmentFormPage),
          },
          {
            path: ':id',
            loadComponent: () =>
              import(
                './features/departments/department-details-page/department-details-page'
              ).then((module) => module.DepartmentDetailsPage),
          },
        ],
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
        canActivate: [roleGuard],
        data: { roles: ['admin', 'hr'] },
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
        canActivate: [roleGuard],
        data: { roles: ['admin'] },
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
