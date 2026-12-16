import { HttpClient, HttpParams } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import {
  Attendance,
  AttendanceListResponse,
  AttendanceStatus,
} from '../models/attendance';

@Injectable({ providedIn: 'root' })
export class AttendanceService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/attendance';

  getToday(): Observable<Attendance | null> {
    return this.http.get<Attendance | null>(`${this.apiUrl}/me/today`);
  }

  checkIn(): Observable<Attendance> {
    return this.http.post<Attendance>(`${this.apiUrl}/me/check-in`, {});
  }

  checkOut(): Observable<Attendance> {
    return this.http.post<Attendance>(`${this.apiUrl}/me/check-out`, {});
  }

  list(params: {
    attendance_date?: string;
    employee_id?: number;
    attendance_status?: AttendanceStatus;
    page?: number;
    page_size?: number;
  } = {}): Observable<AttendanceListResponse> {
    let httpParams = new HttpParams();
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== '') {
        httpParams = httpParams.set(key, String(value));
      }
    }
    return this.http.get<AttendanceListResponse>(this.apiUrl, {
      params: httpParams,
    });
  }
}
