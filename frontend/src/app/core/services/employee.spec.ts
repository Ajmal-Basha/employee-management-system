import { provideHttpClient } from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Employee } from '../models/employee';
import { EmployeeService } from './employee';

describe('EmployeeService', () => {
  let service: EmployeeService;

  const employee: Employee = {
    id: 1,
    employee_id: 'EMP-001',
    user_id: null,
    first_name: 'Amina',
    last_name: 'Khan',
    email: 'amina@example.com',
    phone_number: '9876543210',
    gender: 'female',
    date_of_birth: null,
    address: null,
    profile_photo_url: null,
    department_id: 1,
    designation: 'Software Engineer',
    joining_date: '2026-01-15',
    employment_type: 'full_time',
    salary: 50000,
    status: 'active',
    reporting_manager_id: null,
    created_at: '2026-01-15T10:00:00',
    updated_at: '2026-01-15T10:00:00',
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(EmployeeService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should request a paginated employee list', () => {
    service.list({
      search: 'Amina',
      department_id: 1,
      page: 2,
      page_size: 5,
    }).subscribe((response) => {
      expect(response.items).toEqual([employee]);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne((candidate) =>
      candidate.url === '/api/employees'
      && candidate.params.get('search') === 'Amina'
      && candidate.params.get('department_id') === '1'
      && candidate.params.get('page') === '2'
      && candidate.params.get('page_size') === '5',
    );
    expect(request.request.method).toBe('GET');
    request.flush({
      items: [employee],
      total: 1,
      page: 2,
      page_size: 5,
    });
    http.verify();
  });

  it('should create, get, update, and delete an employee', () => {
    const createRequest = {
      employee_id: 'EMP-001',
      first_name: 'Amina',
      last_name: 'Khan',
      email: 'amina@example.com',
      phone_number: '9876543210',
      gender: 'female' as const,
      department_id: 1,
      designation: 'Software Engineer',
      joining_date: '2026-01-15',
      employment_type: 'full_time' as const,
      salary: 50000,
      status: 'active' as const,
    };

    service.create(createRequest).subscribe();
    let http = TestBed.inject(HttpTestingController);
    let request = http.expectOne('/api/employees');
    expect(request.request.method).toBe('POST');
    request.flush(employee);

    service.getById(1).subscribe();
    request = http.expectOne('/api/employees/1');
    expect(request.request.method).toBe('GET');
    request.flush(employee);

    service.update(1, { designation: 'Senior Engineer' }).subscribe();
    request = http.expectOne('/api/employees/1');
    expect(request.request.method).toBe('PUT');
    request.flush(employee);

    service.delete(1).subscribe();
    request = http.expectOne('/api/employees/1');
    expect(request.request.method).toBe('DELETE');
    request.flush(null);
    http.verify();
  });

  it('should get and update the current employee profile', () => {
    service.getMyProfile().subscribe();
    let http = TestBed.inject(HttpTestingController);
    let request = http.expectOne('/api/employees/me');
    expect(request.request.method).toBe('GET');
    request.flush(employee);

    service.updateMyProfile({
      phone_number: '9123456780',
      address: 'Updated address',
    }).subscribe();
    request = http.expectOne('/api/employees/me');
    expect(request.request.method).toBe('PUT');
    request.flush(employee);
    http.verify();
  });
});
