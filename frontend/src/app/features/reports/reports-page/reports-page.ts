import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ReportService } from '../../../core/services/report';
import { AttendanceReportRow, EmployeeReportRow, LeaveReportRow } from '../../../core/models/report';
import { PageHeader } from '../../../shared/components/page-header/page-header';
import { StatusBadge } from '../../../shared/components/status-badge/status-badge';

@Component({
  imports: [FormsModule, PageHeader, StatusBadge],
  selector: 'app-reports-page',
  styleUrl: './reports-page.css',
  templateUrl: './reports-page.html',
})
export class ReportsPage implements OnInit {
  private readonly reports = inject(ReportService);

  protected readonly activeReport = signal<'employees' | 'attendance' | 'leaves'>('employees');
  protected readonly employees = signal<readonly EmployeeReportRow[]>([]);
  protected readonly attendance = signal<readonly AttendanceReportRow[]>([]);
  protected readonly leaves = signal<readonly LeaveReportRow[]>([]);
  protected readonly loading = signal(false);
  protected readonly errorMessage = signal('');
  protected readonly startDate = signal('');
  protected readonly endDate = signal('');
  protected readonly employeeId = signal<number | undefined>(undefined);

  ngOnInit(): void {
    this.loadEmployees();
  }

  protected selectReport(report: 'employees' | 'attendance' | 'leaves'): void {
    this.activeReport.set(report);
    if (report === 'employees') this.loadEmployees();
    if (report === 'attendance') this.loadAttendance();
    if (report === 'leaves') this.loadLeaves();
  }

  protected loadEmployees(): void {
    this.loading.set(true);
    this.errorMessage.set('');
    this.reports.employees().subscribe({
      next: (rows) => { this.employees.set(rows); this.loading.set(false); },
      error: () => { this.loading.set(false); this.errorMessage.set('Employee report could not be loaded.'); },
    });
  }

  protected loadAttendance(): void {
    this.loading.set(true);
    this.errorMessage.set('');
    this.reports.attendance(this.startDate(), this.endDate(), this.employeeId()).subscribe({
      next: (rows) => { this.attendance.set(rows); this.loading.set(false); },
      error: () => { this.loading.set(false); this.errorMessage.set('Attendance report could not be loaded.'); },
    });
  }

  protected loadLeaves(): void {
    this.loading.set(true);
    this.errorMessage.set('');
    this.reports.leaves(this.startDate(), this.endDate()).subscribe({
      next: (rows) => { this.leaves.set(rows); this.loading.set(false); },
      error: () => { this.loading.set(false); this.errorMessage.set('Leave report could not be loaded.'); },
    });
  }

  protected exportCsv(): void {
    let headers: readonly string[] = [];
    let rows: readonly (readonly (string | number)[])[] = [];

    if (this.activeReport() === 'employees') {
      headers = ['Employee ID', 'Name', 'Email', 'Department', 'Designation', 'Status'];
      rows = this.employees().map((row) => [row.employee_id, row.name, row.email, row.department, row.designation, row.status]);
    } else if (this.activeReport() === 'attendance') {
      headers = ['Date', 'Employee ID', 'Employee', 'Check In', 'Check Out', 'Status', 'Minutes'];
      rows = this.attendance().map((row) => [row.attendance_date, row.employee_id, row.employee_name, row.check_in ?? '', row.check_out ?? '', row.status, row.total_minutes]);
    } else {
      headers = ['Employee ID', 'Employee', 'Type', 'Start Date', 'End Date', 'Days', 'Status'];
      rows = this.leaves().map((row) => [row.employee_id, row.employee_name, row.leave_type, row.start_date, row.end_date, row.total_days, row.status]);
    }

    const csv = [headers, ...rows]
      .map((row) => row.map((value) => `"${String(value).replace(/"/g, '""')}"`).join(','))
      .join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `${this.activeReport()}-report.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }
}
