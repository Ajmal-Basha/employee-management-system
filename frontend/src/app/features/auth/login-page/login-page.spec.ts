import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { LoginPage } from './login-page';

describe('LoginPage', () => {
  let component: LoginPage;
  let fixture: ComponentFixture<LoginPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LoginPage],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(LoginPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should use the WorkHive logo on the login page', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('.login-logo')?.getAttribute('src')).toBe(
      '/workhive-logo.png',
    );
    expect(element.querySelector('.login-brand-panel h2')?.textContent).toContain(
      'WorkHive',
    );
  });

  it('should require valid email and password', () => {
    expect(component['loginForm'].invalid).toBe(true);

    component['loginForm'].setValue({
      email: 'admin@example.com',
      password: 'StrongPassword123!',
    });

    expect(component['loginForm'].valid).toBe(true);
  });
});
