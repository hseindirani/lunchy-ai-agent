import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: 'login',
    title: 'Sign in | Lunchy AI',
    loadComponent: () =>
      import('./features/auth/login/login').then((m) => m.Login),
  },
  {
    path: '',
    loadComponent: () =>
      import('./layout/app-shell/app-shell').then((m) => m.AppShell),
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
          import('./features/dashboard/dashboard').then((m) => m.Dashboard),
      },
      {
        path: 'assistant',
        title: 'AI Assistant | Lunchy AI',
        data: { breadcrumb: 'AI Assistant' },
        loadComponent: () =>
          import('./features/assistant/assistant').then((m) => m.Assistant),
      },
      {
        path: 'purchase-orders',
        title: 'Purchase Orders | Lunchy AI',
        data: { breadcrumb: 'Purchase Orders' },
        loadComponent: () =>
          import('./features/purchase-orders/purchase-orders').then(
            (m) => m.PurchaseOrders,
          ),
      },
      {
        path: 'approvals',
        title: 'Approvals | Lunchy AI',
        data: { breadcrumb: 'Approvals' },
        loadComponent: () =>
          import('./features/approvals/approvals').then((m) => m.Approvals),
      },
    ],
  },
  {
    path: '**',
    redirectTo: 'dashboard',
  },
];