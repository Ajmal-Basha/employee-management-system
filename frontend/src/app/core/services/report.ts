import { HttpClient, HttpParams } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import {
  AttendanceReportRow,
  EmployeeReportRow,
  LeaveReportRow,
} from '../models/report';

@Injectable({ providedIn: 'root' })
export class ReportService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/reports';

  employees(): Observable<readonly EmployeeReportRow[]> {
    return this.http.get<readonly EmployeeReportRow[]>(`${this.apiUrl}/employees`);
  }

  attendance(startDate = '', endDate = '', employeeId?: number): Observable<readonly AttendanceReportRow[]> {
    let params = new HttpParams();
    if (startDate) params = params.set('start_date', startDate);
    if (endDate) params = params.set('end_date', endDate);
    if (employeeId) params = params.set('employee_id', employeeId);
    return this.http.get<readonly AttendanceReportRow[]>(`${this.apiUrl}/attendance`, { params });
  }

  leaves(startDate = '', endDate = ''): Observable<readonly LeaveReportRow[]> {
    let params = new HttpParams();
    if (startDate) params = params.set('start_date', startDate);
    if (endDate) params = params.set('end_date', endDate);
    return this.http.get<readonly LeaveReportRow[]>(`${this.apiUrl}/leaves`, { params });
  }
}
