import { FormControl, Validators } from '@angular/forms';
import { getValidationMessage } from './validation-messages';

describe('getValidationMessage', () => {
  it('should return the default required message', () => {
    const control = new FormControl('', Validators.required);

    expect(getValidationMessage(control, 'Email')).toBe(
      'This field is required.',
    );
  });

  it('should use a custom message when provided', () => {
    const control = new FormControl('', Validators.required);

    expect(
      getValidationMessage(control, 'Email', {
        required: 'Email is required.',
      }),
    ).toBe('Email is required.');
  });

  it('should return an empty message when the control is valid', () => {
    const control = new FormControl('valid@example.com', Validators.email);

    expect(getValidationMessage(control, 'Email')).toBe('');
  });
});
