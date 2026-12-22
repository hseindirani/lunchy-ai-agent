import { inject } from '@angular/core';

import {
  HttpErrorResponse,
  HttpInterceptorFn,
} from '@angular/common/http';

import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';

import { AuthService } from '../auth/auth.service';

export const authErrorInterceptor: HttpInterceptorFn = (
  request,
  next,
) => {
  const auth = inject(AuthService);
  const router = inject(Router);

  return next(request).pipe(
    catchError((error: HttpErrorResponse) => {
      const isAuthEndpoint =
        request.url.startsWith('/api/auth/');

      const isApiRequest =
        request.url.startsWith('/api/');

      if (
        error.status === 401 &&
        isApiRequest &&
        !isAuthEndpoint &&
        auth.isAuthenticated()
      ) {
        auth.clearSession();

        void router.navigate(['/login'], {
          queryParams: { reason: 'session-expired' },
          replaceUrl: true,
        });
      }

      return throwError(() => error);
    }),
  );
};