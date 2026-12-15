import { ComponentFixture, TestBed } from '@angular/core/testing';
import { of } from 'rxjs';
import { EmployeeService } from '../../../core/services/employee';
import { ProfilePage } from './profile-page';

describe('ProfilePage', () => {
  let component: ProfilePage;
  let fixture: ComponentFixture<ProfilePage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ProfilePage],
      providers: [
        {
          provide: EmployeeService,
          useValue: {
            getMyProfile: () =>
              of({
                id: 1,
                employee_id: 'EMP-001',
                user_id: 1,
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
            updateMyProfile: () => of({}),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(ProfilePage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should load and render the current employee profile', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.textContent).toContain('Amina Khan');
    expect(element.textContent).toContain('EMP-001');
  });
});
