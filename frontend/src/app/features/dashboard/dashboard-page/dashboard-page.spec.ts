import { ComponentFixture, TestBed } from '@angular/core/testing';
import { of } from 'rxjs';
import { Dashboard } from '../../../core/services/dashboard';
import { DashboardPage } from './dashboard-page';

describe('DashboardPage', () => {
  let component: DashboardPage;
  let fixture: ComponentFixture<DashboardPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DashboardPage],
      providers: [
        {
          provide: Dashboard,
          useValue: {
            getSummary: () =>
              of({
                total_employees: 0,
                active_employees: 0,
                inactive_employees: 0,
                total_departments: 0,
                present_today: 0,
                absent_today: 0,
                pending_leave_requests: 0,
              }),
            getAttendance: () => of([]),
            getDepartmentStatistics: () => of([]),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(DashboardPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render the dashboard page header', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('app-page-header')).toBeTruthy();
  });

  it('should render dashboard summary cards', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelectorAll('app-summary-card').length).toBe(7);
  });

  it('should render dashboard chart components', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelectorAll('app-bar-chart').length).toBe(2);
  });
});
