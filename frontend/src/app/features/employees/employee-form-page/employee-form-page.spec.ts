import { ComponentFixture, TestBed } from '@angular/core/testing';
import { HttpErrorResponse } from '@angular/common/http';
import {
  ActivatedRoute,
  convertToParamMap,
  provideRouter,
} from '@angular/router';
import { of } from 'rxjs';
import { EmployeeService } from '../../../core/services/employee';
import { EmployeeFormPage } from './employee-form-page';

describe('EmployeeFormPage', () => {
  let component: EmployeeFormPage;
  let fixture: ComponentFixture<EmployeeFormPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [EmployeeFormPage],
      providers: [
        provideRouter([]),
        {
          provide: ActivatedRoute,
          useValue: {
            snapshot: {
              paramMap: convertToParamMap({}),
            },
          },
        },
        {
          provide: EmployeeService,
          useValue: {
            create: () => of({ id: 1 }),
            getById: () => of({}),
            update: () => of({ id: 1 }),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(EmployeeFormPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should validate required employee fields', () => {
    expect(component['form'].invalid).toBe(true);

    component['form'].patchValue({
      employee_id: 'EMP-001',
      first_name: 'Amina',
      last_name: 'Khan',
      email: 'amina@example.com',
      phone_number: '9876543210',
      gender: 'female',
      department_id: 1,
      designation: 'Software Engineer',
      joining_date: '2026-01-15',
      employment_type: 'full_time',
      salary: 50000,
      status: 'active',
    });

    expect(component['form'].valid).toBe(true);
  });

  it('should reject a birth date after the joining date', () => {
    component['form'].patchValue({
      date_of_birth: '2026-02-01',
      joining_date: '2026-01-15',
    });

    expect(component['form'].hasError('birthDateAfterJoining')).toBe(true);
  });

  it('should map a duplicate API error to a clear message', () => {
    component['handleSubmitError'](
      new HttpErrorResponse({
        status: 409,
        error: { detail: 'Employee ID already exists' },
      }),
    );

    expect(component['errorMessage']()).toContain('already exists');
  });
});
