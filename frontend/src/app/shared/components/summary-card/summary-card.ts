import { Component, input } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  imports: [RouterLink],
  selector: 'app-summary-card',
  styleUrl: './summary-card.css',
  templateUrl: './summary-card.html',
})
export class SummaryCard {
  readonly title = input.required<string>();
  readonly value = input.required<number>();
  readonly icon = input('bi-bar-chart');
  readonly tone = input<
    'primary' | 'success' | 'warning' | 'danger' | 'violet' | 'teal' | 'sky' | 'amber'
  >('primary');
  readonly featured = input(false);
  readonly link = input<string | null>(null);
}
