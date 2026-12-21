import { HttpClient, HttpParams } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import {
  LeaveRequest,
  LeaveRequestCreate,
  LeaveRequestListResponse,
  LeaveStatus,
} from '../models/leave';

@Injectable({ providedIn: 'root' })
export class LeaveService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/leaves';

  create(request: LeaveRequestCreate): Observable<LeaveRequest> {
    return this.http.post<LeaveRequest>(`${this.apiUrl}/me`, request);
  }

  listMy(params: { leave_status?: LeaveStatus; page?: number; page_size?: number } = {}): Observable<LeaveRequestListResponse> {
    return this.http.get<LeaveRequestListResponse>(`${this.apiUrl}/me`, { params: this.params(params) });
  }

  list(params: { employee_id?: number; leave_status?: LeaveStatus; page?: number; page_size?: number } = {}): Observable<LeaveRequestListResponse> {
    return this.http.get<LeaveRequestListResponse>(this.apiUrl, { params: this.params(params) });
  }

  approve(id: number, reviewNotes = ''): Observable<LeaveRequest> {
    return this.http.post<LeaveRequest>(`${this.apiUrl}/${id}/approve`, { review_notes: reviewNotes || null });
  }

  reject(id: number, reviewNotes = ''): Observable<LeaveRequest> {
    return this.http.post<LeaveRequest>(`${this.apiUrl}/${id}/reject`, { review_notes: reviewNotes || null });
  }

  cancel(id: number): Observable<LeaveRequest> {
    return this.http.post<LeaveRequest>(`${this.apiUrl}/${id}/cancel`, {});
  }

  private params(values: Record<string, string | number | undefined>): HttpParams {
    let params = new HttpParams();
    for (const [key, value] of Object.entries(values)) {
      if (value !== undefined && value !== null && value !== '') {
        params = params.set(key, String(value));
      }
    }
    return params;
  }
}
