import { Component, input } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-summary-card',
  styleUrl: './summary-card.css',
  templateUrl: './summary-card.html',
})
export class SummaryCard {
  readonly title = input.required<string>();
  readonly value = input.required<number>();
  readonly icon = input('bi-bar-chart');
  readonly tone = input<'primary' | 'success' | 'warning' | 'danger'>(
    'primary',
  );
}
