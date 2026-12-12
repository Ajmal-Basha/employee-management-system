import { ComponentFixture, TestBed } from '@angular/core/testing';
import { AlertMessage } from './alert-message';

describe('AlertMessage', () => {
  let component: AlertMessage;
  let fixture: ComponentFixture<AlertMessage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AlertMessage],
    }).compileComponents();

    fixture = TestBed.createComponent(AlertMessage);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('type', 'success');
    fixture.componentRef.setInput('message', 'Employee saved.');
    fixture.componentRef.setInput('dismissible', true);
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render a success alert', () => {
    const alert = fixture.nativeElement.querySelector(
      '.alert-message',
    ) as HTMLElement;

    expect(alert.textContent).toContain('Employee saved.');
    expect(alert.classList.contains('alert-success')).toBe(true);
  });

  it('should emit when dismissed', () => {
    let dismissed = false;
    component.dismissed.subscribe(() => {
      dismissed = true;
    });

    const button = fixture.nativeElement.querySelector(
      'button',
    ) as HTMLButtonElement;
    button.click();

    expect(dismissed).toBe(true);
  });
});
