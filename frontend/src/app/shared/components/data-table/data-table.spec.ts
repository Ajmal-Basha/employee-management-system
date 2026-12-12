import { ComponentFixture, TestBed } from '@angular/core/testing';
import { DataTable, TableRow } from './data-table';

describe('DataTable', () => {
  let component: DataTable;
  let fixture: ComponentFixture<DataTable>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DataTable],
    }).compileComponents();

    fixture = TestBed.createComponent(DataTable);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('columns', [
      { key: 'name', label: 'Name', sortable: true },
      { key: 'department', label: 'Department' },
    ]);
    fixture.componentRef.setInput('rows', [
      { name: 'Amina Khan', department: 'Engineering' },
    ]);
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render table cells', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.textContent).toContain('Amina Khan');
    expect(element.textContent).toContain('Engineering');
  });

  it('should emit the selected row', () => {
    let selectedRow: TableRow | undefined;
    component.rowSelected.subscribe((row) => {
      selectedRow = row;
    });

    const row = fixture.nativeElement.querySelector(
      'tbody tr',
    ) as HTMLTableRowElement;
    row.click();

    expect(selectedRow?.['name']).toBe('Amina Khan');
  });

  it('should emit a sort change from a sortable header', () => {
    let sortKey = '';
    let direction = '';
    component.sortChanged.subscribe((change) => {
      sortKey = change.key;
      direction = change.direction;
    });

    const sortButton = fixture.nativeElement.querySelector(
      '.sort-button',
    ) as HTMLButtonElement;
    sortButton.click();

    expect(sortKey).toBe('name');
    expect(direction).toBe('asc');
  });
});
