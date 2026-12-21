export type LeaveType = 'sick' | 'casual' | 'vacation' | 'unpaid';
export type LeaveStatus = 'pending' | 'approved' | 'rejected' | 'cancelled';

export interface LeaveRequest {
  id: number;
  employee_id: number;
  employee_name: string;
  employee_code: string;
  leave_type: LeaveType;
  start_date: string;
  end_date: string;
  reason: string;
  status: LeaveStatus;
  reviewed_by: number | null;
  review_notes: string | null;
  total_days: number;
}

export interface LeaveRequestCreate {
  leave_type: LeaveType;
  start_date: string;
  end_date: string;
  reason: string;
}

export interface LeaveRequestListResponse {
  items: LeaveRequest[];
  total: number;
  page: number;
  page_size: number;
}
