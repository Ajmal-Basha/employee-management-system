import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';
import { DepartmentService } from '../../../core/services/department';
import { DepartmentsPage } from './departments-page';

describe('DepartmentsPage', () => {
  let component: DepartmentsPage;
  let fixture: ComponentFixture<DepartmentsPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DepartmentsPage],
      providers: [
        provideRouter([]),
        {
          provide: DepartmentService,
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

    fixture = TestBed.createComponent(DepartmentsPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render department page controls', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('app-page-header')).toBeTruthy();
    expect(element.querySelector('app-search-filter-toolbar')).toBeTruthy();
    expect(element.querySelector('app-data-table')).toBeTruthy();
    expect(element.querySelector('app-pagination')).toBeTruthy();
  });
});
