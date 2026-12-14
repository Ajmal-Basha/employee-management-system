import { Component, computed, input } from '@angular/core';
import { EmptyState } from '../empty-state/empty-state';

export interface ChartValue {
  label: string;
  value: number;
  color: string;
}

export interface ChartItem {
  label: string;
  values: readonly ChartValue[];
}

@Component({
  imports: [EmptyState],
  selector: 'app-bar-chart',
  styleUrl: './bar-chart.css',
  templateUrl: './bar-chart.html',
})
export class BarChart {
  readonly title = input.required<string>();
  readonly items = input.required<readonly ChartItem[]>();
  readonly orientation = input<'vertical' | 'horizontal'>('vertical');
  readonly emptyTitle = input('No chart data');
  readonly emptyMessage = input('Chart data will appear when records are available.');

  private readonly maximumValue = computed(() =>
    this.items().reduce(
      (maximum, item) =>
        Math.max(
          maximum,
          ...item.values.map((series) => series.value),
        ),
      0,
    ),
  );

  protected getPercentage(value: number): number {
    if (this.maximumValue() === 0) {
      return 0;
    }

    return Math.round((value / this.maximumValue()) * 100);
  }
}
