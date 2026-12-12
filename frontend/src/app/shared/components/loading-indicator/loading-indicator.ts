import { Component, input } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-loading-indicator',
  styleUrl: './loading-indicator.css',
  templateUrl: './loading-indicator.html',
})
export class LoadingIndicator {
  readonly label = input('Loading...');
  readonly compact = input(false);
}
