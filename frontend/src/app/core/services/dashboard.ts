import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import { Observable } from 'rxjs';
import {
  AttendanceStatistic,
  DashboardSummary,
  DepartmentStatistic,
} from '../models/dashboard';

@Service()
export class Dashboard {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/dashboard';

  getSummary(): Observable<DashboardSummary> {
    return this.http.get<DashboardSummary>(
      `${this.apiUrl}/summary`,
    );
  }

  getAttendance(): Observable<readonly AttendanceStatistic[]> {
    return this.http.get<readonly AttendanceStatistic[]>(
      `${this.apiUrl}/attendance`,
    );
  }

  getDepartmentStatistics(): Observable<readonly DepartmentStatistic[]> {
    return this.http.get<readonly DepartmentStatistic[]>(
      `${this.apiUrl}/department-statistics`,
    );
  }
}
