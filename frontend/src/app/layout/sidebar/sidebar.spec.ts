import { signal } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { of, throwError, Subject } from 'rxjs';
import { vi } from 'vitest';

import { Sidebar } from './sidebar';
import { AuthService } from '../../core/auth/auth.service';
import { AuthUser } from '../../core/auth/auth.models';

describe('Sidebar', () => {
  let component: Sidebar;
  let fixture: ComponentFixture<Sidebar>;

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

  const user = signal<AuthUser | null>(null);

  const authMock = {
    user: user.asReadonly(),
    logout: vi.fn(),
  };

  beforeEach(async () => {
    user.set(owner);
    authMock.logout.mockReset();

    await TestBed.configureTestingModule({
      imports: [Sidebar],
      providers: [
        provideRouter([]),
        {
          provide: AuthService,
          useValue: authMock,
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(Sidebar);
    component = fixture.componentInstance;

    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should display all four navigation links for an owner', () => {
    const links = fixture.nativeElement.querySelectorAll(
      '.navigation-link',
    );

    expect(links.length).toBe(4);
  });

  it('should hide AI Assistant from a manager', async () => {
    user.set(manager);
    await fixture.whenStable();

    const links = fixture.nativeElement.querySelectorAll(
      '.navigation-link',
    );

    expect(links.length).toBe(3);

    expect(
      fixture.nativeElement.querySelector(
        'a[href="/assistant"]',
      ),
    ).toBeNull();
  });

  it('should display the authenticated username and role', () => {
    const name = fixture.nativeElement.querySelector(
      '.workspace-name',
    );

    const role = fixture.nativeElement.querySelector(
      '.workspace-description',
    );

    expect(name.textContent.trim()).toBe('test-owner');
    expect(role.textContent.trim()).toBe('Owner');
  });

  it('should update the profile when the user changes', async () => {
    user.set(manager);
    await fixture.whenStable();

    const name = fixture.nativeElement.querySelector(
      '.workspace-name',
    );

    const role = fixture.nativeElement.querySelector(
      '.workspace-description',
    );

    expect(name.textContent.trim()).toBe('test-manager');
    expect(role.textContent.trim()).toBe('Manager');
  });

  it('should hide navigation when no user is authenticated', async () => {
    user.set(null);
    await fixture.whenStable();

    const links = fixture.nativeElement.querySelectorAll(
      '.navigation-link',
    );

    expect(links.length).toBe(0);
  });

  it('should support collapsed navigation', async () => {
    fixture.componentRef.setInput('collapsed', true);
    await fixture.whenStable();

    const sidebar = fixture.nativeElement.querySelector(
      '.sidebar',
    );

    expect(sidebar.classList.contains('collapsed')).toBe(true);
  });

  it('should redirect to login after successful logout', () => {
    const router = TestBed.inject(Router);

    const navigate = vi
      .spyOn(router, 'navigate')
      .mockResolvedValue(true);

    authMock.logout.mockReturnValue(of(undefined));

    component.logout();

    expect(authMock.logout).toHaveBeenCalledTimes(1);

    expect(navigate).toHaveBeenCalledWith(
      ['/login'],
      { replaceUrl: true },
    );

    expect(component.loggingOut()).toBe(false);
  });

  it('should display an error when logout fails', () => {
    authMock.logout.mockReturnValue(
      throwError(() => new Error('Server error')),
    );

    component.logout();

    expect(component.logoutError()).toBe(
      'Unable to sign out. Please try again.',
    );

    expect(component.loggingOut()).toBe(false);
  });

  it('should prevent duplicate logout requests', () => {
    const pending = new Subject<void>();

    authMock.logout.mockReturnValue(pending);

    component.logout();
    component.logout();

    expect(authMock.logout).toHaveBeenCalledTimes(1);
    expect(component.loggingOut()).toBe(true);

    pending.complete();

    expect(component.loggingOut()).toBe(false);
  });
});