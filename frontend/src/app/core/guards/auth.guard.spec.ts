import { TestBed } from '@angular/core/testing';

import {
  ActivatedRouteSnapshot,
  RouterStateSnapshot,
  Router,
  provideRouter,
  GuardResult,
} from '@angular/router';

import { firstValueFrom, Observable, of, throwError } from 'rxjs';
import { vi } from 'vitest';

import { AuthService } from '../auth/auth.service';
import { AuthUser } from '../auth/auth.models';
import { authGuard } from './auth.guard';

describe('authGuard', () => {
  const owner: AuthUser = {
    id: 1,
    username: 'test-owner',
    role: 'owner',
  };

  const authMock = {
    restoreSession: vi.fn(),
  };

  let router: Router;

  beforeEach(() => {
    authMock.restoreSession.mockReset();

    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        {
          provide: AuthService,
          useValue: authMock,
        },
      ],
    });

    router = TestBed.inject(Router);
  });

  function executeGuard(): Promise<GuardResult> {
    return TestBed.runInInjectionContext(() =>
      firstValueFrom(
        authGuard(
          {} as ActivatedRouteSnapshot,
          {} as RouterStateSnapshot,
        ) as Observable<GuardResult>,
      ),
    );
  }

  it('should allow authenticated users', async () => {
    authMock.restoreSession.mockReturnValue(of(owner));

    expect(await executeGuard()).toBe(true);
  });

  it('should redirect unauthenticated users to login', async () => {
    authMock.restoreSession.mockReturnValue(of(null));

    expect(await executeGuard()).toEqual(
      router.createUrlTree(['/login']),
    );
  });

  it('should redirect to login when session restoration fails', async () => {
    authMock.restoreSession.mockReturnValue(
      throwError(() => new Error('Connection failed')),
    );

    expect(await executeGuard()).toEqual(
      router.createUrlTree(['/login'], {
        queryParams: { reason: 'connection' },
      }),
    );
  });
});