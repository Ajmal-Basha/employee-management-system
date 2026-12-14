export interface DashboardSummary {
  total_employees: number;
  active_employees: number;
  inactive_employees: number;
  total_departments: number;
  present_today: number;
  absent_today: number;
  pending_leave_requests: number;
}

export interface AttendanceStatistic {
  date: string;
  present: number;
  absent: number;
  on_leave: number;
}

export interface DepartmentStatistic {
  department: string;
  employee_count: number;
}
