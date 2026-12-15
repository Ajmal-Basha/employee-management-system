export type DepartmentStatus = 'active' | 'inactive';

export interface DepartmentCreateRequest {
  name: string;
  description?: string | null;
  status: DepartmentStatus;
  head_employee_id?: number | null;
}

export type DepartmentUpdateRequest = Partial<
  DepartmentCreateRequest
>;

export interface Department {
  id: number;
  name: string;
  description: string | null;
  status: DepartmentStatus;
  head_employee_id: number | null;
  employee_count: number;
  created_at: string;
  updated_at: string;
}

export interface DepartmentListResponse {
  items: Department[];
  total: number;
  page: number;
  page_size: number;
}

export interface DepartmentListParams {
  search?: string;
  status?: DepartmentStatus;
  sort_by?: 'name' | 'status' | 'created_at';
  sort_direction?: 'asc' | 'desc';
  page?: number;
  page_size?: number;
}
