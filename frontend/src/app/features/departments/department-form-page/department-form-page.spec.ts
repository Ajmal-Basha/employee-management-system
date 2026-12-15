import { ComponentFixture, TestBed } from '@angular/core/testing';
import {
  ActivatedRoute,
  convertToParamMap,
  provideRouter,
} from '@angular/router';
import { of } from 'rxjs';
import { DepartmentService } from '../../../core/services/department';
import { DepartmentFormPage } from './department-form-page';

describe('DepartmentFormPage', () => {
  let component: DepartmentFormPage;
  let fixture: ComponentFixture<DepartmentFormPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DepartmentFormPage],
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
          provide: DepartmentService,
          useValue: {
            create: () => of({ id: 1 }),
            getById: () => of({}),
            update: () => of({ id: 1 }),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(DepartmentFormPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should validate required department fields', () => {
    expect(component['form'].invalid).toBe(true);

    component['form'].patchValue({
      name: 'Engineering',
      status: 'active',
    });

    expect(component['form'].valid).toBe(true);
  });
});
