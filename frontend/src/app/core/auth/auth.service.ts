import {
  Injectable,
  computed,
  inject,
  signal,
} from '@angular/core';

import {
  HttpClient,
  HttpErrorResponse,
} from '@angular/common/http';

import {
  Observable,
  catchError,
  finalize,
  map,
  of,
  shareReplay,
  tap,
  throwError,
} from 'rxjs';

import {
  AuthStatus,
  AuthUser,
  LoginRequest,
  UserRole,
} from './auth.models';

@Injectable({
  providedIn: 'root',
})
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/auth';

  private readonly currentUser = signal<AuthUser | null>(null);
  private readonly currentStatus = signal<AuthStatus>('unknown');

  private sessionRequest$: Observable<AuthUser | null> | null = null;

  readonly user = this.currentUser.asReadonly();
  readonly status = this.currentStatus.asReadonly();

  readonly isAuthenticated = computed(
    () => this.status() === 'authenticated',
  );

  readonly isOwner = computed(
    () => this.user()?.role === 'owner',
  );

  readonly isManager = computed(
    () => this.user()?.role === 'manager',
  );

  login(credentials: LoginRequest): Observable<AuthUser> {
    return this.http
      .post<AuthUser>(`${this.baseUrl}/login`, credentials)
      .pipe(
        tap((user) => this.setAuthenticated(user)),
      );
  }

  restoreSession(): Observable<AuthUser | null> {
    if (this.status() !== 'unknown') {
      return of(this.user());
    }

    if (this.sessionRequest$) {
      return this.sessionRequest$;
    }

    this.sessionRequest$ = this.http
      .get<AuthUser>(`${this.baseUrl}/me`)
      .pipe(
        tap((user) => this.setAuthenticated(user)),
        catchError((error: HttpErrorResponse) => {
          if (error.status === 401) {
            this.clearSession();
            return of(null);
          }

          return throwError(() => error);
        }),
        finalize(() => {
          this.sessionRequest$ = null;
        }),
        shareReplay({
          bufferSize: 1,
          refCount: false,
        }),
      );

    return this.sessionRequest$;
  }

  logout(): Observable<void> {
    return this.http
      .post<void>(`${this.baseUrl}/logout`, null)
      .pipe(
        tap(() => this.clearSession()),
      );
  }

  hasRole(...roles: UserRole[]): boolean {
    const user = this.user();

    return user !== null && roles.includes(user.role);
  }

  clearSession(): void {
    this.currentUser.set(null);
    this.currentStatus.set('unauthenticated');
  }

  private setAuthenticated(user: AuthUser): void {
    this.currentUser.set(user);
    this.currentStatus.set('authenticated');
  }
}