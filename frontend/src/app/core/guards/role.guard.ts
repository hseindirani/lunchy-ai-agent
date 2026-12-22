import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';

import { AuthService } from '../auth/auth.service';
import { UserRole } from '../auth/auth.models';

export const roleGuard = (
  ...allowedRoles: UserRole[]
): CanActivateFn => {
  return () => {
    const auth = inject(AuthService);
    const router = inject(Router);

    return auth.restoreSession().pipe(
      map((user) => {
        if (!user) {
          return router.createUrlTree(['/login']);
        }

        return allowedRoles.includes(user.role)
          ? true
          : router.createUrlTree(['/dashboard']);
      }),
      catchError(() =>
        of(
          router.createUrlTree(['/login'], {
            queryParams: { reason: 'connection' },
          }),
        ),
      ),
    );
  };
};