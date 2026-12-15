import { ComponentFixture, TestBed } from '@angular/core/testing';
import {
  ActivatedRoute,
  convertToParamMap,
  provideRouter,
} from '@angular/router';
import { of } from 'rxjs';
import { DepartmentService } from '../../../core/services/department';
import { DepartmentDetailsPage } from './department-details-page';

describe('DepartmentDetailsPage', () => {
  let component: DepartmentDetailsPage;
  let fixture: ComponentFixture<DepartmentDetailsPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DepartmentDetailsPage],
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
          provide: DepartmentService,
          useValue: {
            getById: () =>
              of({
                id: 1,
                name: 'Engineering',
                description: 'Engineering team',
                status: 'active',
                head_employee_id: null,
                employee_count: 1,
                created_at: '2026-01-15T10:00:00',
                updated_at: '2026-01-15T10:00:00',
              }),
            getEmployees: () =>
              of([
                {
                  id: 1,
                  employee_id: 'EMP-001',
                  first_name: 'Amina',
                  last_name: 'Khan',
                  designation: 'Software Engineer',
                  status: 'active',
                },
              ]),
            delete: () => of(void 0),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(DepartmentDetailsPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render department details and employees', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.textContent).toContain('Engineering');
    expect(element.textContent).toContain('EMP-001');
  });
});
