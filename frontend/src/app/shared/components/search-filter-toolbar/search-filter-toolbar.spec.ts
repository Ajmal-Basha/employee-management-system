import { ComponentFixture, TestBed } from '@angular/core/testing';
import { SearchFilterToolbar } from './search-filter-toolbar';

describe('SearchFilterToolbar', () => {
  let component: SearchFilterToolbar;
  let fixture: ComponentFixture<SearchFilterToolbar>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [SearchFilterToolbar],
    }).compileComponents();

    fixture = TestBed.createComponent(SearchFilterToolbar);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('searchValue', 'Amina');
    fixture.componentRef.setInput('filterValue', 'active');
    fixture.componentRef.setInput('filterOptions', [
      { value: 'active', label: 'Active' },
      { value: 'inactive', label: 'Inactive' },
    ]);
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should emit search changes', () => {
    let searchValue = '';
    component.searchChanged.subscribe((value) => {
      searchValue = value;
    });

    const input = fixture.nativeElement.querySelector(
      'input',
    ) as HTMLInputElement;
    input.value = 'Khan';
    input.dispatchEvent(new Event('input'));

    expect(searchValue).toBe('Khan');
  });

  it('should emit filter changes and clear events', () => {
    let filterValue = '';
    let cleared = false;
    component.filterChanged.subscribe((value) => {
      filterValue = value;
    });
    component.cleared.subscribe(() => {
      cleared = true;
    });

    const select = fixture.nativeElement.querySelector(
      'select',
    ) as HTMLSelectElement;
    select.value = 'inactive';
    select.dispatchEvent(new Event('change'));

    const clearButton = fixture.nativeElement.querySelector(
      '.toolbar button',
    ) as HTMLButtonElement;
    clearButton.click();

    expect(filterValue).toBe('inactive');
    expect(cleared).toBe(true);
  });
});
