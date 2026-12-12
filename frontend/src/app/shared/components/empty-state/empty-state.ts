import { Component, input, output } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-empty-state',
  styleUrl: './empty-state.css',
  templateUrl: './empty-state.html',
})
export class EmptyState {
  readonly title = input.required<string>();
  readonly message = input('');
  readonly icon = input('bi-inbox');
  readonly actionLabel = input('');
  readonly action = output<void>();

  protected handleAction(): void {
    this.action.emit();
  }
}
