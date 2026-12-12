import { ComponentFixture, TestBed } from '@angular/core/testing';
import { StatusBadge } from './status-badge';

describe('StatusBadge', () => {
  let component: StatusBadge;
  let fixture: ComponentFixture<StatusBadge>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [StatusBadge],
    }).compileComponents();

    fixture = TestBed.createComponent(StatusBadge);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('status', 'Active');
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render the provided status', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('.status-badge')?.textContent).toContain(
      'Active',
    );
  });

  it('should apply the success style for an active status', () => {
    const badge = fixture.nativeElement.querySelector(
      '.status-badge',
    ) as HTMLElement;

    expect(badge.classList.contains('status-success')).toBe(true);
  });
});
