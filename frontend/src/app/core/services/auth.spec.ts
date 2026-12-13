import { provideHttpClient } from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Auth } from './auth';

describe('Auth', () => {
  let service: Auth;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(Auth);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should post login credentials', () => {
    const response = {
      access_token: 'test-token',
      token_type: 'bearer',
      user: {
        id: 1,
        email: 'admin@example.com',
        full_name: 'Admin User',
        role: 'admin',
        is_active: true,
      },
    };

    service.login({
      email: 'admin@example.com',
      password: 'StrongPassword123!',
    }).subscribe((result) => {
      expect(result).toEqual(response);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/auth/login');
    expect(request.request.method).toBe('POST');
    expect(request.request.body).toEqual({
      email: 'admin@example.com',
      password: 'StrongPassword123!',
    });
    request.flush(response);
    http.verify();

    expect(service.getAccessToken()).toBe('test-token');
    expect(service.currentUser()?.email).toBe('admin@example.com');
    expect(service.isAuthenticated()).toBe(true);
  });

  it('should load the current user from the API', () => {
    const user = {
      id: 1,
      email: 'admin@example.com',
      full_name: 'Admin User',
      role: 'admin',
      is_active: true,
    };

    service.getCurrentUser().subscribe((result) => {
      expect(result).toEqual(user);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/auth/me');
    expect(request.request.method).toBe('GET');
    request.flush(user);
    http.verify();

    expect(service.currentUser()?.full_name).toBe('Admin User');
  });

  it('should clear the session on logout', () => {
    localStorage.setItem('ems_access_token', 'test-token');
    localStorage.setItem(
      'ems_current_user',
      JSON.stringify({
        id: 1,
        email: 'admin@example.com',
        full_name: 'Admin User',
        role: 'admin',
        is_active: true,
      }),
    );
    service.restoreSession();

    service.logoutFromServer().subscribe();

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/auth/logout');
    expect(request.request.method).toBe('POST');
    request.flush(null);
    http.verify();

    expect(service.getAccessToken()).toBeNull();
    expect(service.currentUser()).toBeNull();
    expect(service.isAuthenticated()).toBe(false);
  });
});
