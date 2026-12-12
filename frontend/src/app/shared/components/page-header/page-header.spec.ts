import { ComponentFixture, TestBed } from '@angular/core/testing';
import { PageHeader } from './page-header';

describe('PageHeader', () => {
  let component: PageHeader;
  let fixture: ComponentFixture<PageHeader>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PageHeader],
    }).compileComponents();

    fixture = TestBed.createComponent(PageHeader);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('title', 'Dashboard');
    fixture.componentRef.setInput('subtitle', 'Application overview');
    fixture.componentRef.setInput('actionLabel', 'Refresh');
    fixture.detectChanges();
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should render title, subtitle, and action', () => {
    const element = fixture.nativeElement as HTMLElement;

    expect(element.querySelector('h1')?.textContent).toContain('Dashboard');
    expect(element.querySelector('p')?.textContent).toContain('Application overview');
    expect(element.querySelector('button')?.textContent).toContain('Refresh');
  });

  it('should emit when the action is clicked', () => {
    let emitted = false;
    component.action.subscribe(() => {
      emitted = true;
    });

    const button = fixture.nativeElement.querySelector(
      'button',
    ) as HTMLButtonElement;
    button.click();

    expect(emitted).toBe(true);
  });
});
