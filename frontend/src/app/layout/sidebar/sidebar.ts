import {
  ChangeDetectionStrategy,
  Component,
  input,
  output,
} from '@angular/core';

import { RouterLink, RouterLinkActive } from '@angular/router';
import { MatTooltipModule } from '@angular/material/tooltip';

interface NavigationItem {
  label: string;
  icon: string;
  route: string;
}

@Component({
  selector: 'app-sidebar',
  imports: [RouterLink, RouterLinkActive, MatTooltipModule],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Sidebar {
  readonly collapsed = input(false);
  readonly navigationSelected = output<void>();

  readonly navigationItems: NavigationItem[] = [
    {
      label: 'Overview',
      icon: 'pi-th-large',
      route: '/dashboard',
    },
    {
      label: 'AI Assistant',
      icon: 'pi-sparkles',
      route: '/assistant',
    },
    {
      label: 'Purchase Orders',
      icon: 'pi-shopping-bag',
      route: '/purchase-orders',
    },
    {
      label: 'Approvals',
      icon: 'pi-check-circle',
      route: '/approvals',
    },
  ];
}