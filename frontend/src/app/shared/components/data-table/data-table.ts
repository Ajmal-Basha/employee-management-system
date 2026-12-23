import { Component, input, output } from '@angular/core';
import { EmptyState } from '../empty-state/empty-state';
import { StatusBadge } from '../status-badge/status-badge';

export interface TableColumn {
  key: string;
  label: string;
  sortable?: boolean;
}

export type TableRow = Record<string, unknown>;
export type SortDirection = 'asc' | 'desc';

export interface SortChange {
  key: string;
  direction: SortDirection;
}

@Component({
  imports: [EmptyState, StatusBadge],
  selector: 'app-data-table',
  styleUrl: './data-table.css',
  templateUrl: './data-table.html',
})
export class DataTable {
  readonly columns = input.required<readonly TableColumn[]>();
  readonly rows = input.required<readonly TableRow[]>();
  readonly emptyTitle = input('No records found');
  readonly emptyMessage = input('There are no records to display.');
  readonly sortKey = input('');
  readonly sortDirection = input<SortDirection | null>(null);
  readonly rowSelected = output<TableRow>();
  readonly sortChanged = output<SortChange>();

  protected getCellValue(row: TableRow, column: TableColumn): string {
    const value = row[column.key];

    if (value === null || value === undefined) {
      return '';
    }

    return String(value);
  }

  protected selectRow(row: TableRow): void {
    this.rowSelected.emit(row);
  }

  protected getAriaSort(column: TableColumn): 'ascending' | 'descending' | 'none' {
    if (!column.sortable || this.sortKey() !== column.key) {
      return 'none';
    }

    return this.sortDirection() === 'desc' ? 'descending' : 'ascending';
  }

  protected sortColumn(column: TableColumn): void {
    if (!column.sortable) {
      return;
    }

    const direction =
      this.sortKey() === column.key && this.sortDirection() === 'asc'
        ? 'desc'
        : 'asc';

    this.sortChanged.emit({ key: column.key, direction });
  }
}
