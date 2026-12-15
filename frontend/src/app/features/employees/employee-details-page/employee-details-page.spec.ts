import { ComponentFixture, TestBed } from '@angular/core/testing';
import {
  ActivatedRoute,
  convertToParamMap,
  provideRouter,
} from '@angular/router';
import { of } from 'rxjs';
import { EmployeeService } from '../../../core/services/employee';
import { EmployeeDetailsPage } from './employee-details-page';

describe('EmployeeDetailsPage', () => {
  let component: EmployeeDetailsPage;
  let fixture: ComponentFixture<EmployeeDetailsPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [EmployeeDetailsPage],
      providers: [
        provideRouter([]),
        {
          provide: ActivatedRoute,
          useValue: {
            snapshot: {
              paramMap: convertToParamMap({ id: '1' }),
            },
          },
        },
        {
          provide: EmployeeService,
          useValue: {
            getById: () =>
              of({
                id: 1,
                employee_id: 'EMP-001',
                user_id: null,
                first_name: 'Amina',
                last_name: 'Khan',
                email: 'amina@example.com',
                phone_number: '9876543210',
                gender: 'female',
                date_of_birth: null,
                address: null,
                profile_photo_url: null,
                department_id: 1,
                designation: 'Software Engineer',
                joining_date: '2026-01-15',
                employment_type: 'full_time',
                salary: 50000,
                status: 'active',
                reporting_manager_id: null,
                created_at: '2026-01-15T10:00:00',
                updated_at: '2026-01-15T10:00:00',
              }),
            delete: () => of(void 0),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(EmployeeDetailsPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render the employee details', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.textContent).toContain('Amina Khan');
    expect(element.textContent).toContain('EMP-001');
  });
});
