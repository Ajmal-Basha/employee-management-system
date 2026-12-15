import { HttpClient, HttpParams } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import { Observable } from 'rxjs';
import {
  Department,
  DepartmentCreateRequest,
  DepartmentListParams,
  DepartmentListResponse,
  DepartmentUpdateRequest,
} from '../models/department';
import { Employee } from '../models/employee';

@Service()
export class DepartmentService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = '/api/departments';

  list(
    params: DepartmentListParams = {},
  ): Observable<DepartmentListResponse> {
    let httpParams = new HttpParams();

    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== '') {
        httpParams = httpParams.set(key, String(value));
      }
    }

    return this.http.get<DepartmentListResponse>(
      this.apiUrl,
      { params: httpParams },
    );
  }

  getById(departmentId: number): Observable<Department> {
    return this.http.get<Department>(
      `${this.apiUrl}/${departmentId}`,
    );
  }

  getEmployees(departmentId: number): Observable<Employee[]> {
    return this.http.get<Employee[]>(
      `${this.apiUrl}/${departmentId}/employees`,
    );
  }

  create(request: DepartmentCreateRequest): Observable<Department> {
    return this.http.post<Department>(
      this.apiUrl,
      request,
    );
  }

  update(
    departmentId: number,
    request: DepartmentUpdateRequest,
  ): Observable<Department> {
    return this.http.put<Department>(
      `${this.apiUrl}/${departmentId}`,
      request,
    );
  }

  delete(departmentId: number): Observable<void> {
    return this.http.delete<void>(
      `${this.apiUrl}/${departmentId}`,
    );
  }
}
