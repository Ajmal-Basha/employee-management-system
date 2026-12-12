import { routes } from './app.routes';

describe('application routes', () => {
  it('should define login, admin shell, and wildcard routes', () => {
    expect(routes[0].path).toBe('login');
    expect(routes[1].path).toBe('');
    expect(routes[2].path).toBe('**');
  });

  it('should define every Phase 2 admin page', () => {
    const adminRoutes = routes[1].children ?? [];
    const paths = adminRoutes.map((route) => route.path);

    expect(paths).toEqual([
      '',
      'dashboard',
      'employees',
      'departments',
      'attendance',
      'leaves',
      'reports',
      'profile',
      'settings',
    ]);
  });
});
