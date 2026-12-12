import { ComponentFixture, TestBed } from '@angular/core/testing';
import { DashboardPage } from './dashboard-page';

describe('DashboardPage', () => {
  let component: DashboardPage;
  let fixture: ComponentFixture<DashboardPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DashboardPage],
    }).compileComponents();

    fixture = TestBed.createComponent(DashboardPage);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render the shared UI architecture preview', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('app-page-header')).toBeTruthy();
    expect(element.querySelector('app-search-filter-toolbar')).toBeTruthy();
    expect(element.querySelector('app-data-table')).toBeTruthy();
    expect(element.querySelector('app-pagination')).toBeTruthy();
  });
});
