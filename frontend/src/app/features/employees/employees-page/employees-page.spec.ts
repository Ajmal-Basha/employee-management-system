import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';
import { EmployeeService } from '../../../core/services/employee';
import { EmployeesPage } from './employees-page';

describe('EmployeesPage', () => {
  let component: EmployeesPage;
  let fixture: ComponentFixture<EmployeesPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [EmployeesPage],
      providers: [
        provideRouter([]),
        {
          provide: EmployeeService,
          useValue: {
            list: () =>
              of({
                items: [],
                total: 0,
                page: 1,
                page_size: 10,
              }),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(EmployeesPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render employee page controls', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('app-page-header')).toBeTruthy();
    expect(element.querySelector('app-search-filter-toolbar')).toBeTruthy();
    expect(element.querySelector('app-data-table')).toBeTruthy();
    expect(element.querySelector('app-pagination')).toBeTruthy();
  });
});
