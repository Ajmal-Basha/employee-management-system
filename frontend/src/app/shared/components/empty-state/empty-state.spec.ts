import { ComponentFixture, TestBed } from '@angular/core/testing';
import { EmptyState } from './empty-state';

describe('EmptyState', () => {
  let component: EmptyState;
  let fixture: ComponentFixture<EmptyState>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [EmptyState],
    }).compileComponents();

    fixture = TestBed.createComponent(EmptyState);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('title', 'No records found');
    fixture.componentRef.setInput('message', 'Add a record to get started.');
    fixture.componentRef.setInput('actionLabel', 'Add record');
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render title, message, and action', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('h2')?.textContent).toContain(
      'No records found',
    );
    expect(element.querySelector('p')?.textContent).toContain(
      'Add a record to get started.',
    );
    expect(element.querySelector('button')?.textContent).toContain(
      'Add record',
    );
  });

  it('should emit when the action is clicked', () => {
    let emitted = false;
    component.action.subscribe(() => {
      emitted = true;
    });

    const button = fixture.nativeElement.querySelector(
      'button',
    ) as HTMLButtonElement;
    button.click();

    expect(emitted).toBe(true);
  });
});
