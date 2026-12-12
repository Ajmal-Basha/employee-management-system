import { Component, input } from '@angular/core';
import { AbstractControl } from '@angular/forms';
import {
  getValidationMessage,
  ValidationMessages,
} from '../../utils/validation-messages';

@Component({
  imports: [],
  selector: 'app-form-field-error',
  styleUrl: './form-field-error.css',
  templateUrl: './form-field-error.html',
})
export class FormFieldError {
  readonly control = input.required<AbstractControl>();
  readonly fieldName = input.required<string>();
  readonly customMessages = input<ValidationMessages>({});

  protected shouldShowError(): boolean {
    const control = this.control();
    return control.invalid && (control.dirty || control.touched);
  }

  protected getErrorMessage(): string {
    return getValidationMessage(
      this.control(),
      this.fieldName(),
      this.customMessages(),
    );
  }
}
