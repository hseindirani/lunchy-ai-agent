import { TestBed } from '@angular/core/testing';

import {
  provideHttpClient,
  HttpErrorResponse,
} from '@angular/common/http';

import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';

import { AuthService } from './auth.service';
import { AuthUser } from './auth.models';

describe('AuthService', () => {
  let service: AuthService;
  let http: HttpTestingController;

  const owner: AuthUser = {
    id: 1,
    username: 'test-owner',
    role: 'owner',
  };

  const manager: AuthUser = {
    id: 2,
    username: 'test-manager',
    role: 'manager',
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
      ],
    });

    service = TestBed.inject(AuthService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
  });

  it('should start with an unknown authentication state', () => {
    expect(service.status()).toBe('unknown');
    expect(service.user()).toBeNull();
    expect(service.isAuthenticated()).toBe(false);
  });

  it('should authenticate an owner successfully', () => {
    const credentials = {
      username: 'test-owner',
      password: 'test-password',
    };

    service.login(credentials).subscribe((user) => {
      expect(user).toEqual(owner);
    });

    const request = http.expectOne('/api/auth/login');

    expect(request.request.method).toBe('POST');
    expect(request.request.body).toEqual(credentials);

    request.flush(owner);

    expect(service.user()).toEqual(owner);
    expect(service.status()).toBe('authenticated');
    expect(service.isAuthenticated()).toBe(true);
    expect(service.isOwner()).toBe(true);
    expect(service.isManager()).toBe(false);
  });

  it('should authenticate a manager with the correct role', () => {
    service.login({
      username: 'test-manager',
      password: 'test-password',
    }).subscribe();

    http.expectOne('/api/auth/login').flush(manager);

    expect(service.isAuthenticated()).toBe(true);
    expect(service.isManager()).toBe(true);
    expect(service.isOwner()).toBe(false);
    expect(service.hasRole('owner')).toBe(false);
    expect(service.hasRole('owner', 'manager')).toBe(true);
  });

  it('should not authenticate invalid credentials', () => {
    let receivedError: HttpErrorResponse | undefined;

    service.login({
      username: 'invalid',
      password: 'invalid',
    }).subscribe({
      error: (error) => {
        receivedError = error;
      },
    });

    http.expectOne('/api/auth/login').flush(
      { detail: 'Invalid credentials.' },
      {
        status: 401,
        statusText: 'Unauthorized',
      },
    );

    expect(receivedError?.status).toBe(401);
    expect(service.user()).toBeNull();
    expect(service.isAuthenticated()).toBe(false);
  });

  it('should restore an existing session', () => {
    service.restoreSession().subscribe((user) => {
      expect(user).toEqual(owner);
    });

    const request = http.expectOne('/api/auth/me');

    expect(request.request.method).toBe('GET');

    request.flush(owner);

    expect(service.isAuthenticated()).toBe(true);
    expect(service.user()).toEqual(owner);
  });

  it('should clear the session when restoration returns 401', () => {
    service.restoreSession().subscribe((user) => {
      expect(user).toBeNull();
    });

    http.expectOne('/api/auth/me').flush(
      { detail: 'Authentication required.' },
      {
        status: 401,
        statusText: 'Unauthorized',
      },
    );

    expect(service.status()).toBe('unauthenticated');
    expect(service.user()).toBeNull();
  });

  it('should preserve unknown state when the backend fails', () => {
    let receivedError: HttpErrorResponse | undefined;

    service.restoreSession().subscribe({
      error: (error) => {
        receivedError = error;
      },
    });

    http.expectOne('/api/auth/me').flush(
      { detail: 'Server error.' },
      {
        status: 500,
        statusText: 'Internal Server Error',
      },
    );

    expect(receivedError?.status).toBe(500);
    expect(service.status()).toBe('unknown');
  });

  it('should share simultaneous session restoration requests', () => {
    const results: (AuthUser | null)[] = [];

    service.restoreSession().subscribe((user) => {
      results.push(user);
    });

    service.restoreSession().subscribe((user) => {
      results.push(user);
    });

    http.expectOne('/api/auth/me').flush(owner);

    expect(results).toEqual([owner, owner]);
    expect(service.isAuthenticated()).toBe(true);
  });

  it('should reuse an already restored session', () => {
    service.restoreSession().subscribe();

    http.expectOne('/api/auth/me').flush(owner);

    service.restoreSession().subscribe((user) => {
      expect(user).toEqual(owner);
    });

    http.expectNone('/api/auth/me');
  });

  it('should clear authentication after successful logout', () => {
    service.restoreSession().subscribe();

    http.expectOne('/api/auth/me').flush(owner);

    service.logout().subscribe();

    const request = http.expectOne('/api/auth/logout');

    expect(request.request.method).toBe('POST');

    request.flush(null, {
      status: 204,
      statusText: 'No Content',
    });

    expect(service.user()).toBeNull();
    expect(service.status()).toBe('unauthenticated');
    expect(service.isAuthenticated()).toBe(false);
  });

  it('should preserve authentication if logout fails', () => {
    service.restoreSession().subscribe();

    http.expectOne('/api/auth/me').flush(owner);

    service.logout().subscribe({
      error: (error) => {
        expect(error.status).toBe(500);
      },
    });

    http.expectOne('/api/auth/logout').flush(
      { detail: 'Server error.' },
      {
        status: 500,
        statusText: 'Internal Server Error',
      },
    );

    expect(service.user()).toEqual(owner);
    expect(service.isAuthenticated()).toBe(true);
  });

  it('should clear authentication state explicitly', () => {
    service.restoreSession().subscribe();

    http.expectOne('/api/auth/me').flush(owner);

    service.clearSession();

    expect(service.user()).toBeNull();
    expect(service.status()).toBe('unauthenticated');
    expect(service.hasRole('owner')).toBe(false);
  });
});