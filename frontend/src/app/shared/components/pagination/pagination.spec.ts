import { ComponentFixture, TestBed } from '@angular/core/testing';
import { Pagination } from './pagination';

describe('Pagination', () => {
  let component: Pagination;
  let fixture: ComponentFixture<Pagination>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Pagination],
    }).compileComponents();

    fixture = TestBed.createComponent(Pagination);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('currentPage', 2);
    fixture.componentRef.setInput('pageSize', 10);
    fixture.componentRef.setInput('totalItems', 35);
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should display the current item range', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('.pagination-range')?.textContent).toContain(
      '11–20 of 35',
    );
  });

  it('should emit the next page', () => {
    let selectedPage = 0;
    component.pageChange.subscribe((page) => {
      selectedPage = page;
    });

    const nextButton = fixture.nativeElement.querySelector(
      '[aria-label="Next page"]',
    ) as HTMLButtonElement;
    nextButton.click();

    expect(selectedPage).toBe(3);
  });
});
