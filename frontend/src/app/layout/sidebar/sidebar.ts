import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  computed,
  inject,
  input,
  output,
  signal,
} from '@angular/core';

import {
  Router,
  RouterLink,
  RouterLinkActive,
} from '@angular/router';

import { MatTooltipModule } from '@angular/material/tooltip';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { finalize } from 'rxjs';

import { AuthService } from '../../core/auth/auth.service';
import { UserRole } from '../../core/auth/auth.models';

interface NavigationItem {
  label: string;
  icon: string;
  route: string;
  roles: UserRole[];
}

@Component({
  selector: 'app-sidebar',
  imports: [RouterLink, RouterLinkActive, MatTooltipModule],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Sidebar {
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);

  readonly collapsed = input(false);
  readonly navigationSelected = output<void>();

  readonly user = this.auth.user;
  readonly loggingOut = signal(false);
  readonly logoutError = signal<string | null>(null);

  readonly userInitial = computed(
    () => this.user()?.username.charAt(0).toUpperCase() ?? '',
  );

  readonly roleLabel = computed(() => {
    const role = this.user()?.role;

    if (role === 'owner') return 'Owner';
    if (role === 'manager') return 'Manager';

    return '';
  });

  private readonly allNavigationItems: NavigationItem[] = [
    {
      label: 'Overview',
      icon: 'pi-th-large',
      route: '/dashboard',
      roles: ['owner', 'manager'],
    },
    {
      label: 'AI Assistant',
      icon: 'pi-sparkles',
      route: '/assistant',
      roles: ['owner'],
    },
    {
      label: 'Purchase Orders',
      icon: 'pi-shopping-bag',
      route: '/purchase-orders',
      roles: ['owner', 'manager'],
    },
    {
      label: 'Approvals',
      icon: 'pi-check-circle',
      route: '/approvals',
      roles: ['owner', 'manager'],
    },
  ];

  readonly navigationItems = computed(() => {
    const role = this.user()?.role;

    if (!role) {
      return [];
    }

    return this.allNavigationItems.filter(
      (item) => item.roles.includes(role),
    );
  });

  logout(): void {
    if (this.loggingOut()) {
      return;
    }

    this.logoutError.set(null);
    this.loggingOut.set(true);

    this.auth
      .logout()
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.loggingOut.set(false)),
      )
      .subscribe({
        next: () => {
          this.navigationSelected.emit();

          void this.router.navigate(['/login'], {
            replaceUrl: true,
          });
        },
        error: () => {
          this.logoutError.set(
            'Unable to sign out. Please try again.',
          );
        },
      });
  }
}