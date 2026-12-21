export type UserRole = 'admin' | 'hr' | 'employee';

export interface AuthUser {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: 'bearer';
  user: AuthUser;
}

export interface ProfileUpdateRequest {
  email: string;
  full_name: string;
}

export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
}
