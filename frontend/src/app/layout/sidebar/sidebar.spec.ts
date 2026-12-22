import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { Sidebar } from './sidebar';

describe('Sidebar', () => {
  let component: Sidebar;
  let fixture: ComponentFixture<Sidebar>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Sidebar],
      providers: [provideRouter([])],
    }).compileComponents();

    fixture = TestBed.createComponent(Sidebar);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should display all four navigation links', () => {
    const links = fixture.nativeElement.querySelectorAll(
      '.navigation-link',
    );

    expect(links.length).toBe(4);
  });

  it('should support collapsed navigation', async () => {
    fixture.componentRef.setInput('collapsed', true);
    await fixture.whenStable();

    const sidebar = fixture.nativeElement.querySelector('.sidebar');

    expect(sidebar.classList.contains('collapsed')).toBe(true);
  });
});