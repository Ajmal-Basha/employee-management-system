import { Component, input, output } from '@angular/core';

export interface FilterOption {
  value: string;
  label: string;
}

@Component({
  imports: [],
  selector: 'app-search-filter-toolbar',
  styleUrl: './search-filter-toolbar.css',
  templateUrl: './search-filter-toolbar.html',
})
export class SearchFilterToolbar {
  readonly searchValue = input('');
  readonly filterValue = input('');
  readonly filterOptions = input<readonly FilterOption[]>([]);
  readonly searchPlaceholder = input('Search...');
  readonly filterPlaceholder = input('All');
  readonly clearLabel = input('Clear');
  readonly searchChanged = output<string>();
  readonly filterChanged = output<string>();
  readonly cleared = output<void>();

  protected handleSearch(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.searchChanged.emit(input.value);
  }

  protected handleFilter(event: Event): void {
    const select = event.target as HTMLSelectElement;
    this.filterChanged.emit(select.value);
  }

  protected clear(): void {
    this.cleared.emit();
  }
}
