export type Gender =
  | 'male'
  | 'female'
  | 'non_binary'
  | 'prefer_not_to_say';

export type EmploymentType =
  | 'full_time'
  | 'part_time'
  | 'contract'
  | 'intern';

export type EmployeeStatus = 'active' | 'inactive';

export interface EmployeeCreateRequest {
  employee_id: string;
  user_id?: number | null;
  first_name: string;
  last_name: string;
  email: string;
  phone_number: string;
  gender: Gender;
  date_of_birth?: string | null;
  address?: string | null;
  profile_photo_url?: string | null;
  department_id: number;
  designation: string;
  joining_date: string;
  employment_type: EmploymentType;
  salary: number;
  status: EmployeeStatus;
  reporting_manager_id?: number | null;
}

export type EmployeeUpdateRequest = Partial<
  Omit<EmployeeCreateRequest, 'employee_id' | 'user_id'>
>;

export interface EmployeeProfileUpdateRequest {
  phone_number?: string;
  date_of_birth?: string | null;
  address?: string | null;
  profile_photo_url?: string | null;
}

export interface Employee {
  id: number;
  employee_id: string;
  user_id: number | null;
  first_name: string;
  last_name: string;
  email: string;
  phone_number: string;
  gender: Gender;
  date_of_birth: string | null;
  address: string | null;
  profile_photo_url: string | null;
  department_id: number;
  designation: string;
  joining_date: string;
  employment_type: EmploymentType;
  salary: number;
  status: EmployeeStatus;
  reporting_manager_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface EmployeeListResponse {
  items: Employee[];
  total: number;
  page: number;
  page_size: number;
}

export interface EmployeeListParams {
  search?: string;
  department_id?: number;
  status?: EmployeeStatus;
  sort_by?: string;
  sort_direction?: 'asc' | 'desc';
  page?: number;
  page_size?: number;
}
