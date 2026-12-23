import { Component, computed, input } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-status-badge',
  styleUrl: './status-badge.css',
  templateUrl: './status-badge.html',
})
export class StatusBadge {
  readonly status = input.required<string>();

  protected readonly normalizedStatus = computed(() =>
    this.status().trim().toLowerCase(),
  );

  protected readonly statusClass = computed(() => {
    switch (this.normalizedStatus()) {
      case 'active':
      case 'approved':
      case 'present':
        return 'status-success';
      case 'inactive':
      case 'rejected':
      case 'absent':
        return 'status-danger';
      case 'late':
      case 'pending':
      case 'half day':
      case 'half_day':
      case 'on leave':
      case 'cancelled':
        return 'status-warning';
      default:
        return 'status-neutral';
    }
  });
}
