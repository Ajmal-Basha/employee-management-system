import { ComponentFixture, TestBed } from '@angular/core/testing';
import { ConfirmationDialog } from './confirmation-dialog';

describe('ConfirmationDialog', () => {
  let component: ConfirmationDialog;
  let fixture: ComponentFixture<ConfirmationDialog>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ConfirmationDialog],
    }).compileComponents();

    fixture = TestBed.createComponent(ConfirmationDialog);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('open', true);
    fixture.componentRef.setInput('message', 'Delete this employee?');
    fixture.componentRef.setInput('destructive', true);
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render the confirmation message', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('[role="dialog"]')?.textContent).toContain(
      'Delete this employee?',
    );
  });

  it('should emit confirm and cancel events', () => {
    let confirmed = false;
    let cancelled = false;
    component.confirmed.subscribe(() => {
      confirmed = true;
    });
    component.cancelled.subscribe(() => {
      cancelled = true;
    });

    const buttons = fixture.nativeElement.querySelectorAll(
      'button',
    ) as NodeListOf<HTMLButtonElement>;
    buttons[0].click();
    buttons[1].click();

    expect(cancelled).toBe(true);
    expect(confirmed).toBe(true);
  });
});
