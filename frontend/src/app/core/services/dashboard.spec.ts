import { provideHttpClient } from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Dashboard } from './dashboard';

describe('Dashboard', () => {
  let service: Dashboard;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(Dashboard);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should request the dashboard summary', () => {
    const response = {
      total_employees: 0,
      active_employees: 0,
      inactive_employees: 0,
      total_departments: 0,
      present_today: 0,
      absent_today: 0,
      pending_leave_requests: 0,
    };

    service.getSummary().subscribe((summary) => {
      expect(summary).toEqual(response);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/dashboard/summary');
    expect(request.request.method).toBe('GET');
    request.flush(response);
    http.verify();
  });

  it('should request attendance statistics', () => {
    service.getAttendance().subscribe((statistics) => {
      expect(statistics).toEqual([]);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/dashboard/attendance');
    expect(request.request.method).toBe('GET');
    request.flush([]);
    http.verify();
  });

  it('should request department statistics', () => {
    service.getDepartmentStatistics().subscribe((statistics) => {
      expect(statistics).toEqual([]);
    });

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne('/api/dashboard/department-statistics');
    expect(request.request.method).toBe('GET');
    request.flush([]);
    http.verify();
  });
});
