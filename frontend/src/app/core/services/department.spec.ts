import { provideHttpClient } from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Department } from '../models/department';
import { DepartmentService } from './department';

describe('DepartmentService', () => {
  let service: DepartmentService;

  const department: Department = {
    id: 1,
    name: 'Engineering',
    description: 'Engineering team',
    status: 'active',
    head_employee_id: null,
    employee_count: 0,
    created_at: '2026-01-15T10:00:00',
    updated_at: '2026-01-15T10:00:00',
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(DepartmentService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should request a paginated department list', () => {
    service.list({
      search: 'Eng',
      status: 'active',
      page: 2,
      page_size: 5,
    }).subscribe((response) => {
      expect(response.items).toEqual([department]);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne((candidate) =>
      candidate.url === '/api/departments'
      && candidate.params.get('search') === 'Eng'
      && candidate.params.get('status') === 'active'
      && candidate.params.get('page') === '2'
      && candidate.params.get('page_size') === '5',
    );
    expect(request.request.method).toBe('GET');
    request.flush({
      items: [department],
      total: 1,
      page: 2,
      page_size: 5,
    });
    http.verify();
  });

  it('should create, get, update, and delete a department', () => {
    service.create({
      name: 'Engineering',
      description: 'Engineering team',
      status: 'active',
    }).subscribe();
    let http = TestBed.inject(HttpTestingController);
    let request = http.expectOne('/api/departments');
    expect(request.request.method).toBe('POST');
    request.flush(department);

    service.getById(1).subscribe();
    request = http.expectOne('/api/departments/1');
    expect(request.request.method).toBe('GET');
    request.flush(department);

    service.update(1, { description: 'Updated' }).subscribe();
    request = http.expectOne('/api/departments/1');
    expect(request.request.method).toBe('PUT');
    request.flush(department);

    service.delete(1).subscribe();
    request = http.expectOne('/api/departments/1');
    expect(request.request.method).toBe('DELETE');
    request.flush(null);
    http.verify();
  });

  it('should request employees assigned to a department', () => {
    service.getEmployees(1).subscribe((employees) => {
      expect(employees).toEqual([]);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/departments/1/employees');
    expect(request.request.method).toBe('GET');
    request.flush([]);
    http.verify();
  });
});
