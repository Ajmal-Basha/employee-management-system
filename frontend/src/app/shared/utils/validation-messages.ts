import { AbstractControl } from '@angular/forms';

export type ValidationMessages = Record<string, string>;

const defaultMessages: ValidationMessages = {
  required: 'This field is required.',
  email: 'Enter a valid email address.',
  minlength: 'The value is too short.',
  maxlength: 'The value is too long.',
  pattern: 'The value has an invalid format.',
  min: 'The value is below the allowed minimum.',
  max: 'The value exceeds the allowed maximum.',
};

export function getValidationMessage(
  control: AbstractControl,
  fieldName: string,
  customMessages: ValidationMessages = {},
): string {
  if (!control.errors) {
    return '';
  }

  const errorKey = Object.keys(control.errors)[0];
  const customMessage = customMessages[errorKey];
  const defaultMessage = defaultMessages[errorKey];

  if (customMessage) {
    return customMessage;
  }

  if (defaultMessage) {
    return defaultMessage;
  }

  return `${fieldName} is invalid.`;
}
