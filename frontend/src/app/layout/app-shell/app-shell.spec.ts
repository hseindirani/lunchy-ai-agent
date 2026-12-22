import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { BreakpointObserver } from '@angular/cdk/layout';
import { of } from 'rxjs';

import { AppShell } from './app-shell';

describe('AppShell', () => {
  let component: AppShell;
  let fixture: ComponentFixture<AppShell>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AppShell],
      providers: [
        provideRouter([]),
        {
          provide: BreakpointObserver,
          useValue: {
            observe: () =>
              of({
                matches: false,
                breakpoints: {},
              }),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(AppShell);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render the application layout', () => {
    const element = fixture.nativeElement;

    expect(element.querySelector('app-sidebar')).toBeTruthy();
    expect(element.querySelector('app-header')).toBeTruthy();
    expect(element.querySelector('router-outlet')).toBeTruthy();
  });

  it('should collapse and expand the desktop sidebar', () => {
    expect(component.sidebarCollapsed()).toBe(false);

    component.toggleSidebar();
    expect(component.sidebarCollapsed()).toBe(true);

    component.toggleSidebar();
    expect(component.sidebarCollapsed()).toBe(false);
  });
});