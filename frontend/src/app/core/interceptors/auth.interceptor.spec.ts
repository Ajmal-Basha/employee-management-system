import {
  HttpClient,
  provideHttpClient,
  withInterceptors,
} from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { vi } from 'vitest';
import { authInterceptor } from './auth.interceptor';

describe('authInterceptor', () => {
  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([authInterceptor])),
        provideHttpClientTesting(),
        provideRouter([]),
      ],
    });
  });

  afterEach(() => {
    TestBed.inject(HttpTestingController).verify();
  });

  it('should add the stored bearer token', () => {
    localStorage.setItem('ems_access_token', 'test-token');
    const http = TestBed.inject(HttpClient);

    http.get('/protected').subscribe();

    const request = TestBed.inject(HttpTestingController).expectOne(
      '/protected',
    );
    expect(request.request.headers.get('Authorization')).toBe(
      'Bearer test-token',
    );
    request.flush({});
  });

  it('should clear the session and navigate to login on 401', () => {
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
    const router = TestBed.inject(Router);
    const navigateSpy = vi.spyOn(router, 'navigate').mockResolvedValue(true);
    const http = TestBed.inject(HttpClient);

    http.get('/protected').subscribe({
      error: () => undefined,
    });

    const request = TestBed.inject(HttpTestingController).expectOne(
      '/protected',
    );
    request.flush(
      { detail: 'Unauthorized' },
      { status: 401, statusText: 'Unauthorized' },
    );

    expect(localStorage.getItem('ems_access_token')).toBeNull();
    expect(localStorage.getItem('ems_current_user')).toBeNull();
    expect(navigateSpy).toHaveBeenCalledWith(['/login']);
  });
});
