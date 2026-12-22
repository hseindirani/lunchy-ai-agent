import { TestBed } from '@angular/core/testing';

import {
  HttpClient,
  HttpErrorResponse,
  provideHttpClient,
  withInterceptors,
} from '@angular/common/http';

import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';

import { Router, provideRouter } from '@angular/router';
import { vi } from 'vitest';

import { AuthService } from '../auth/auth.service';
import { authErrorInterceptor } from './auth-error.interceptor';

describe('authErrorInterceptor', () => {
  let http: HttpClient;
  let controller: HttpTestingController;
  let router: Router;

  const authMock = {
    isAuthenticated: vi.fn(),
    clearSession: vi.fn(),
  };

  beforeEach(() => {
    authMock.isAuthenticated.mockReset();
    authMock.clearSession.mockReset();

    authMock.isAuthenticated.mockReturnValue(true);

    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),

        provideHttpClient(
          withInterceptors([authErrorInterceptor]),
        ),

        provideHttpClientTesting(),

        {
          provide: AuthService,
          useValue: authMock,
        },
      ],
    });

    http = TestBed.inject(HttpClient);
    controller = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);

    vi.spyOn(router, 'navigate').mockResolvedValue(true);
  });

  afterEach(() => {
    controller.verify();
  });

  function simulateError(
    url: string,
    status: number,
  ): HttpErrorResponse | undefined {
    let receivedError: HttpErrorResponse | undefined;

    http.get(url).subscribe({
      error: (error) => {
        receivedError = error;
      },
    });

    controller.expectOne(url).flush(
      { detail: 'Request failed.' },
      {
        status,
        statusText: 'Request failed',
      },
    );

    return receivedError;
  }

  it('should allow successful API responses', () => {
    const response = { items: [] };

    http.get('/api/purchase-orders').subscribe((result) => {
      expect(result).toEqual(response);
    });

    controller
      .expectOne('/api/purchase-orders')
      .flush(response);

    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('should clear expired sessions and redirect to login', () => {
    const error = simulateError(
      '/api/purchase-orders',
      401,
    );

    expect(error?.status).toBe(401);

    expect(authMock.clearSession).toHaveBeenCalledTimes(1);

    expect(router.navigate).toHaveBeenCalledWith(
      ['/login'],
      {
        queryParams: { reason: 'session-expired' },
        replaceUrl: true,
      },
    );
  });

  it('should preserve authentication on forbidden requests', () => {
    const error = simulateError(
      '/api/conversations',
      403,
    );

    expect(error?.status).toBe(403);
    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('should not interfere with login errors', () => {
    let receivedError: HttpErrorResponse | undefined;

    http.post('/api/auth/login', {
      username: 'invalid',
      password: 'invalid',
    }).subscribe({
      error: (error) => {
        receivedError = error;
      },
    });

    controller.expectOne('/api/auth/login').flush(
      { detail: 'Invalid credentials.' },
      {
        status: 401,
        statusText: 'Unauthorized',
      },
    );

    expect(receivedError?.status).toBe(401);
    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('should leave session restoration errors to AuthService', () => {
    const error = simulateError('/api/auth/me', 401);

    expect(error?.status).toBe(401);
    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('should not redirect an already unauthenticated user', () => {
    authMock.isAuthenticated.mockReturnValue(false);

    simulateError('/api/purchase-orders', 401);

    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('should ignore unauthorized non-API requests', () => {
    simulateError('/assets/private.json', 401);

    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('should preserve authentication on server errors', () => {
    const error = simulateError(
      '/api/purchase-orders',
      500,
    );

    expect(error?.status).toBe(500);
    expect(authMock.clearSession).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });
});