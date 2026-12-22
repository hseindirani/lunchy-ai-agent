import { Routes } from '@angular/router';

import { authGuard } from './core/guards/auth.guard';
import { guestGuard } from './core/guards/guest.guard';
import { roleGuard } from './core/guards/role.guard';

export const routes: Routes = [
  {
    path: 'login',
    title: 'Sign in | Lunchy AI',
    canActivate: [guestGuard],
    loadComponent: () =>
      import('./features/auth/login/login').then(
        (m) => m.Login,
      ),
  },
  {
    path: '',
    canActivate: [authGuard],
    canActivateChild: [authGuard],
    loadComponent: () =>
      import('./layout/app-shell/app-shell').then(
        (m) => m.AppShell,
      ),
    children: [
      {
        path: '',
        pathMatch: 'full',
        redirectTo: 'dashboard',
      },
      {
        path: 'dashboard',
        title: 'Overview | Lunchy AI',
        data: { breadcrumb: 'Overview' },
        loadComponent: () =>
          import('./features/dashboard/dashboard').then(
            (m) => m.Dashboard,
          ),
      },
      {
        path: 'assistant',
        title: 'AI Assistant | Lunchy AI',
        data: { breadcrumb: 'AI Assistant' },
        canActivate: [roleGuard('owner')],
        loadComponent: () =>
          import('./features/assistant/assistant').then(
            (m) => m.Assistant,
          ),
      },
      {
        path: 'purchase-orders',
        title: 'Purchase Orders | Lunchy AI',
        data: { breadcrumb: 'Purchase Orders' },
        canActivate: [roleGuard('owner', 'manager')],
        loadComponent: () =>
          import(
            './features/purchase-orders/purchase-orders'
          ).then((m) => m.PurchaseOrders),
      },
      {
        path: 'approvals',
        title: 'Approvals | Lunchy AI',
        data: { breadcrumb: 'Approvals' },
        canActivate: [roleGuard('owner', 'manager')],
        loadComponent: () =>
          import('./features/approvals/approvals').then(
            (m) => m.Approvals,
          ),
      },
    ],
  },
  {
    path: '**',
    redirectTo: 'dashboard',
  },
];