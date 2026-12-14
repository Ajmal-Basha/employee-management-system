import { ComponentFixture, TestBed } from '@angular/core/testing';
import { BarChart } from './bar-chart';

describe('BarChart', () => {
  let component: BarChart;
  let fixture: ComponentFixture<BarChart>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [BarChart],
    }).compileComponents();

    fixture = TestBed.createComponent(BarChart);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('title', 'Attendance');
    fixture.componentRef.setInput('items', [
      {
        label: 'Monday',
        values: [
          { label: 'Present', value: 12, color: '#2563eb' },
          { label: 'Absent', value: 2, color: '#ef4444' },
        ],
      },
    ]);
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render chart labels and values', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.textContent).toContain('Attendance');
    expect(element.textContent).toContain('Monday');
    expect(element.textContent).toContain('12');
  });
});
