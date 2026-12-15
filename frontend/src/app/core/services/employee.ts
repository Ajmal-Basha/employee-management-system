import { HttpClient, HttpParams } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import { Observable } from 'rxjs';
import {
  Employee,
  EmployeeCreateRequest,
  EmployeeListParams,
  EmployeeListResponse,
  EmployeeProfileUpdateRequest,
  EmployeeUpdateRequest,
} from '../models/employee';

@Service()
export class EmployeeService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/employees';

  list(
    params: EmployeeListParams = {},
  ): Observable<EmployeeListResponse> {
    let httpParams = new HttpParams();

    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== '') {
        httpParams = httpParams.set(key, String(value));
      }
    }

    return this.http.get<EmployeeListResponse>(
      this.apiUrl,
      { params: httpParams },
    );
  }

  getById(employeeId: number): Observable<Employee> {
    return this.http.get<Employee>(
      `${this.apiUrl}/${employeeId}`,
    );
  }

  getMyProfile(): Observable<Employee> {
    return this.http.get<Employee>(
      `${this.apiUrl}/me`,
    );
  }

  updateMyProfile(
    request: EmployeeProfileUpdateRequest,
  ): Observable<Employee> {
    return this.http.put<Employee>(
      `${this.apiUrl}/me`,
      request,
    );
  }

  create(request: EmployeeCreateRequest): Observable<Employee> {
    return this.http.post<Employee>(
      this.apiUrl,
      request,
    );
  }

  update(
    employeeId: number,
    request: EmployeeUpdateRequest,
  ): Observable<Employee> {
    return this.http.put<Employee>(
      `${this.apiUrl}/${employeeId}`,
      request,
    );
  }

  delete(employeeId: number): Observable<void> {
    return this.http.delete<void>(
      `${this.apiUrl}/${employeeId}`,
    );
  }
}
