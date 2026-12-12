import { Component, computed, input, output } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-alert-message',
  styleUrl: './alert-message.css',
  templateUrl: './alert-message.html',
})
export class AlertMessage {
  readonly type = input<'success' | 'error' | 'warning' | 'info'>('info');
  readonly message = input.required<string>();
  readonly dismissible = input(false);
  readonly dismissed = output<void>();

  protected readonly alertClass = computed(() => `alert-${this.type()}`);

  protected readonly iconClass = computed(() => {
    switch (this.type()) {
      case 'success':
        return 'bi-check-circle';
      case 'error':
        return 'bi-x-circle';
      case 'warning':
        return 'bi-exclamation-triangle';
      default:
        return 'bi-info-circle';
    }
  });

  protected dismiss(): void {
    this.dismissed.emit();
  }
}
