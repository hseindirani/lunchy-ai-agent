export type UserRole = 'owner' | 'manager';

export interface AuthUser {
  id: number;
  username: string;
  role: UserRole;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface AuthError {
  detail: string;
}

export type AuthStatus =
  | 'unknown'
  | 'authenticated'
  | 'unauthenticated';