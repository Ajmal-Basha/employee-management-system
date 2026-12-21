import { HttpClient } from '@angular/common/http';
import { computed, inject, signal, Service } from '@angular/core';
import { finalize, Observable, tap } from 'rxjs';
import {
  AuthUser,
  LoginRequest,
  LoginResponse,
  PasswordChangeRequest,
  ProfileUpdateRequest,
} from '../models/auth';

@Service()
export class Auth {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/auth';
  private readonly tokenKey = 'ems_access_token';
  private readonly userKey = 'ems_current_user';

  readonly currentUser = signal<AuthUser | null>(null);
  readonly isAuthenticated = computed(() => this.currentUser() !== null);

  constructor() {
    this.restoreSession();
  }

  login(credentials: LoginRequest): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(
      `${this.apiUrl}/login`,
      credentials,
    ).pipe(
      tap((response) => {
        this.storeSession(response);
      }),
    );
  }

  getCurrentUser(): Observable<AuthUser> {
    return this.http.get<AuthUser>(`${this.apiUrl}/me`).pipe(
      tap((user) => {
        this.currentUser.set(user);
        localStorage.setItem(this.userKey, JSON.stringify(user));
      }),
    );
  }

  getAccessToken(): string | null {
    return localStorage.getItem(this.tokenKey);
  }

  updateProfile(request: ProfileUpdateRequest): Observable<AuthUser> {
    return this.http.put<AuthUser>(`${this.apiUrl}/me`, request).pipe(
      tap((user) => {
        this.currentUser.set(user);
        localStorage.setItem(this.userKey, JSON.stringify(user));
      }),
    );
  }

  changePassword(request: PasswordChangeRequest): Observable<{ message: string }> {
    return this.http.post<{ message: string }>(
      `${this.apiUrl}/me/password`,
      request,
    );
  }

  logout(): void {
    this.clearSession();
  }

  logoutFromServer(): Observable<void> {
    return this.http.post<void>(
      `${this.apiUrl}/logout`,
      {},
    ).pipe(
      finalize(() => {
        this.clearSession();
      }),
    );
  }

  clearSession(): void {
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.userKey);
    this.currentUser.set(null);
  }

  restoreSession(): void {
    const token = localStorage.getItem(this.tokenKey);
    const storedUser = localStorage.getItem(this.userKey);

    if (!token || !storedUser) {
      this.logout();
      return;
    }

    try {
      const user = JSON.parse(storedUser) as AuthUser;
      this.currentUser.set(user);
    } catch (error) {
      if (error instanceof SyntaxError) {
        this.logout();
        return;
      }

      throw error;
    }
  }

  private storeSession(response: LoginResponse): void {
    localStorage.setItem(this.tokenKey, response.access_token);
    localStorage.setItem(this.userKey, JSON.stringify(response.user));
    this.currentUser.set(response.user);
  }
}
