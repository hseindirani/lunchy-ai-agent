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
import { AuthUser, UserRole } from '../auth/auth.models';
import { roleGuard } from './role.guard';

describe('roleGuard', () => {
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

  function executeGuard(
    ...roles: UserRole[]
  ): Promise<GuardResult> {
    return TestBed.runInInjectionContext(() =>
      firstValueFrom(
        roleGuard(...roles)(
          {} as ActivatedRouteSnapshot,
          {} as RouterStateSnapshot,
        ) as Observable<GuardResult>,
      ),
    );
  }

  it('should allow an owner to access owner-only routes', async () => {
    authMock.restoreSession.mockReturnValue(of(owner));

    expect(await executeGuard('owner')).toBe(true);
  });

  it('should prevent a manager from accessing owner-only routes', async () => {
    authMock.restoreSession.mockReturnValue(of(manager));

    expect(await executeGuard('owner')).toEqual(
      router.createUrlTree(['/dashboard']),
    );
  });

  it('should allow a manager to access shared routes', async () => {
    authMock.restoreSession.mockReturnValue(of(manager));

    expect(
      await executeGuard('owner', 'manager'),
    ).toBe(true);
  });

  it('should allow an owner to access shared routes', async () => {
    authMock.restoreSession.mockReturnValue(of(owner));

    expect(
      await executeGuard('owner', 'manager'),
    ).toBe(true);
  });

  it('should redirect unauthenticated users to login', async () => {
    authMock.restoreSession.mockReturnValue(of(null));

    expect(await executeGuard('owner')).toEqual(
      router.createUrlTree(['/login']),
    );
  });

  it('should deny access when session restoration fails', async () => {
    authMock.restoreSession.mockReturnValue(
      throwError(() => new Error('Connection failed')),
    );

    expect(await executeGuard('owner')).toEqual(
      router.createUrlTree(['/login'], {
        queryParams: { reason: 'connection' },
      }),
    );
  });
});