export interface EmployeeReportRow {
  employee_id: string;
  name: string;
  email: string;
  department: string;
  designation: string;
  status: string;
}

export interface AttendanceReportRow {
  attendance_date: string;
  employee_id: string;
  employee_name: string;
  check_in: string | null;
  check_out: string | null;
  status: string;
  total_minutes: number;
}

export interface LeaveReportRow {
  employee_id: string;
  employee_name: string;
  leave_type: string;
  start_date: string;
  end_date: string;
  total_days: number;
  status: string;
}
