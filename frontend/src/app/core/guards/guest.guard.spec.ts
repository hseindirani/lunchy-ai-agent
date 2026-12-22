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
import { guestGuard } from './guest.guard';

describe('guestGuard', () => {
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
        guestGuard(
          {} as ActivatedRouteSnapshot,
          {} as RouterStateSnapshot,
        ) as Observable<GuardResult>,
      ),
    );
  }

  it('should allow unauthenticated users to access login', async () => {
    authMock.restoreSession.mockReturnValue(of(null));

    expect(await executeGuard()).toBe(true);
  });

  it('should redirect authenticated users to dashboard', async () => {
    authMock.restoreSession.mockReturnValue(of(owner));

    expect(await executeGuard()).toEqual(
      router.createUrlTree(['/dashboard']),
    );
  });

  it('should allow login access when session restoration fails', async () => {
    authMock.restoreSession.mockReturnValue(
      throwError(() => new Error('Connection failed')),
    );

    expect(await executeGuard()).toBe(true);
  });
});