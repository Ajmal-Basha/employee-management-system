import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import {
  ActivatedRouteSnapshot,
  CanActivateFn,
  provideRouter,
  RouterStateSnapshot,
  UrlTree,
} from '@angular/router';
import { AuthUser } from '../models/auth';
import { Auth } from '../services/auth';
import { roleGuard } from './role-guard';

describe('roleGuard', () => {
  const currentUser = signal<AuthUser | null>(null);
  const authMock = {
    currentUser,
  };
  const executeGuard: CanActivateFn = (...guardParameters) =>
    TestBed.runInInjectionContext(() => roleGuard(...guardParameters));

  beforeEach(() => {
    currentUser.set(null);
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        { provide: Auth, useValue: authMock },
      ],
    });
  });

  it('should allow a role listed in route data', () => {
    currentUser.set({
      id: 1,
      email: 'admin@example.com',
      full_name: 'Admin User',
      role: 'admin',
      is_active: true,
    });
    const route = {
      data: { roles: ['admin', 'hr'] },
    } as unknown as ActivatedRouteSnapshot;

    const result = executeGuard(route, {
      url: '/employees',
    } as RouterStateSnapshot);

    expect(result).toBe(true);
  });

  it('should redirect an unauthorized role to dashboard', () => {
    currentUser.set({
      id: 2,
      email: 'employee@example.com',
      full_name: 'Employee User',
      role: 'employee',
      is_active: true,
    });
    const route = {
      data: { roles: ['admin', 'hr'] },
    } as unknown as ActivatedRouteSnapshot;

    const result = executeGuard(route, {
      url: '/employees',
    } as RouterStateSnapshot) as UrlTree;

    expect(result).toBeInstanceOf(UrlTree);
    expect(result.toString()).toBe('/dashboard');
  });
});
