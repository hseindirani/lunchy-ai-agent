import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { of, throwError, Subject } from 'rxjs';
import { vi } from 'vitest';

import { Login } from './login';
import { AuthService } from '../../../core/auth/auth.service';
import { AuthUser } from '../../../core/auth/auth.models';

describe('Login', () => {
  let component: Login;
  let fixture: ComponentFixture<Login>;

  const owner: AuthUser = {
    id: 1,
    username: 'test-owner',
    role: 'owner',
  };

  const authMock = {
    login: vi.fn(),
  };

  beforeEach(async () => {
    authMock.login.mockReset();

    await TestBed.configureTestingModule({
      imports: [Login],
      providers: [
        provideRouter([]),
        {
          provide: AuthService,
          useValue: authMock,
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(Login);
    component = fixture.componentInstance;

    await fixture.whenStable();
  });

  function enterCredentials(): void {
    component.form.setValue({
      username: 'test-owner',
      password: 'test-password',
    });
  }

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should start with an invalid empty form', () => {
    expect(component.form.invalid).toBe(true);
  });

  it('should not submit an invalid form', () => {
    component.submit();

    expect(authMock.login).not.toHaveBeenCalled();
    expect(component.form.controls.username.touched).toBe(true);
    expect(component.form.controls.password.touched).toBe(true);
  });

  it('should toggle password visibility', () => {
    expect(component.passwordVisible()).toBe(false);

    component.togglePasswordVisibility();

    expect(component.passwordVisible()).toBe(true);

    component.togglePasswordVisibility();

    expect(component.passwordVisible()).toBe(false);
  });

  it('should submit credentials and redirect after login', () => {
    const router = TestBed.inject(Router);

    const navigate = vi
      .spyOn(router, 'navigate')
      .mockResolvedValue(true);

    authMock.login.mockReturnValue(of(owner));

    enterCredentials();
    component.submit();

    expect(authMock.login).toHaveBeenCalledWith({
      username: 'test-owner',
      password: 'test-password',
    });

    expect(navigate).toHaveBeenCalledWith(['/dashboard']);
    expect(component.loading()).toBe(false);
  });

  it('should display an error for invalid credentials', () => {
    authMock.login.mockReturnValue(
      throwError(
        () => new HttpErrorResponse({ status: 401 }),
      ),
    );

    enterCredentials();
    component.submit();

    expect(component.errorMessage()).toBe(
      'Incorrect username or password.',
    );

    expect(component.loading()).toBe(false);
  });

  it('should display an error for forbidden requests', () => {
    authMock.login.mockReturnValue(
      throwError(
        () => new HttpErrorResponse({ status: 403 }),
      ),
    );

    enterCredentials();
    component.submit();

    expect(component.errorMessage()).toBe(
      'Access denied. Please contact your administrator.',
    );
  });

  it('should display an error when the server is unavailable', () => {
    authMock.login.mockReturnValue(
      throwError(
        () => new HttpErrorResponse({ status: 500 }),
      ),
    );

    enterCredentials();
    component.submit();

    expect(component.errorMessage()).toBe(
      'Unable to connect to the server. Please try again.',
    );

    expect(component.loading()).toBe(false);
  });

  it('should prevent duplicate login submissions', () => {
    const pending = new Subject<AuthUser>();

    authMock.login.mockReturnValue(pending);

    enterCredentials();

    component.submit();
    component.submit();

    expect(authMock.login).toHaveBeenCalledTimes(1);
    expect(component.loading()).toBe(true);

    pending.complete();

    expect(component.loading()).toBe(false);
  });
});