import { Component, input, output } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-page-header',
  styleUrl: './page-header.css',
  templateUrl: './page-header.html',
})
export class PageHeader {
  readonly title = input.required<string>();
  readonly subtitle = input('');
  readonly actionLabel = input('');
  readonly actionIcon = input('bi-plus-lg');
  readonly actionDisabled = input(false);
  readonly action = output<void>();

  protected handleAction(): void {
    this.action.emit();
  }
}
