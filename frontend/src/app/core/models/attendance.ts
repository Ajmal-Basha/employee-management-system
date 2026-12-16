export type AttendanceStatus =
  | 'present'
  | 'absent'
  | 'late'
  | 'half_day';

export interface Attendance {
  id: number;
  employee_id: number;
  employee_name: string;
  employee_code: string;
  attendance_date: string;
  check_in: string | null;
  check_out: string | null;
  status: AttendanceStatus;
  total_minutes: number;
  notes: string | null;
}

export interface AttendanceListResponse {
  items: Attendance[];
  total: number;
  page: number;
  page_size: number;
}
