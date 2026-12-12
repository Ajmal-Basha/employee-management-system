import { ComponentFixture, TestBed } from '@angular/core/testing';
import { FormControl, Validators } from '@angular/forms';
import { FormFieldError } from './form-field-error';

describe('FormFieldError', () => {
  let component: FormFieldError;
  let fixture: ComponentFixture<FormFieldError>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [FormFieldError],
    }).compileComponents();

    fixture = TestBed.createComponent(FormFieldError);
    component = fixture.componentInstance;
    const control = new FormControl('', Validators.required);
    control.markAsTouched();
    fixture.componentRef.setInput('control', control);
    fixture.componentRef.setInput('fieldName', 'Email');
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render a required validation message', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('.form-field-error')?.textContent).toContain(
      'This field is required.',
    );
  });

  it('should render a custom validation message', () => {
    fixture.componentRef.setInput('customMessages', {
      required: 'Email is required.',
    });
    fixture.detectChanges();

    const element = fixture.nativeElement as HTMLElement;
    expect(element.querySelector('.form-field-error')?.textContent).toContain(
      'Email is required.',
    );
  });
});
