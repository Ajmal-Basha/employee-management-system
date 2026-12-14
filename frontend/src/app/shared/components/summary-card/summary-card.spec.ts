import { ComponentFixture, TestBed } from '@angular/core/testing';
import { SummaryCard } from './summary-card';

describe('SummaryCard', () => {
  let component: SummaryCard;
  let fixture: ComponentFixture<SummaryCard>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [SummaryCard],
    }).compileComponents();

    fixture = TestBed.createComponent(SummaryCard);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('title', 'Total employees');
    fixture.componentRef.setInput('value', 42);
    fixture.componentRef.setInput('icon', 'bi-person-badge');
    fixture.componentRef.setInput('tone', 'success');
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render title and value', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.textContent).toContain('Total employees');
    expect(element.textContent).toContain('42');
  });
});
