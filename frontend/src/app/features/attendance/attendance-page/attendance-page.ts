import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Attendance } from '../../../core/models/attendance';
import { AttendanceService } from '../../../core/services/attendance';
import { Auth } from '../../../core/services/auth';
import { PageHeader } from '../../../shared/components/page-header/page-header';
import { StatusBadge } from '../../../shared/components/status-badge/status-badge';

@Component({
  imports: [FormsModule, PageHeader, StatusBadge],
  selector: 'app-attendance-page',
  styleUrl: './attendance-page.css',
  templateUrl: './attendance-page.html',
})
export class AttendancePage implements OnInit {
  private readonly attendanceService = inject(AttendanceService);
  private readonly authService = inject(Auth);

  protected readonly todayRecord = signal<Attendance | null>(null);
  protected readonly records = signal<readonly Attendance[]>([]);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');
  protected readonly noticeMessage = signal('');
  protected readonly selectedDate = signal(
    new Date().toISOString().slice(0, 10),
  );
  protected readonly employeeFilter = signal<number | undefined>(undefined);

  protected readonly canManage = signal(false);

  ngOnInit(): void {
    this.canManage.set(
      this.authService.currentUser()?.role === 'admin' ||
        this.authService.currentUser()?.role === 'hr',
    );
    this.loadToday();
    if (this.canManage()) {
      this.loadRecords();
    }
  }

  protected loadToday(): void {
    this.loading.set(true);
    this.errorMessage.set('');
    this.attendanceService.getToday().subscribe({
      next: (record) => {
        this.todayRecord.set(record);
        this.loading.set(false);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set(
          'Attendance information could not be loaded. Make sure you are linked to an employee profile.',
        );
      },
    });
  }

  protected loadRecords(): void {
    this.attendanceService
      .list({
        attendance_date: this.selectedDate(),
        ...(this.employeeFilter()
          ? { employee_id: this.employeeFilter() }
          : {}),
        page: 1,
        page_size: 100,
      })
      .subscribe({
        next: (response) => this.records.set(response.items),
        error: () => this.errorMessage.set('Attendance records could not be loaded.'),
      });
  }

  protected checkIn(): void {
    this.attendanceService.checkIn().subscribe({
      next: (record) => {
        this.todayRecord.set(record);
        this.noticeMessage.set('Checked in successfully.');
        if (this.canManage()) {
          this.loadRecords();
        }
      },
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Check-in failed.'),
    });
  }

  protected checkOut(): void {
    this.attendanceService.checkOut().subscribe({
      next: (record) => {
        this.todayRecord.set(record);
        this.noticeMessage.set('Checked out successfully.');
        if (this.canManage()) {
          this.loadRecords();
        }
      },
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Check-out failed.'),
    });
  }

  protected formatMinutes(minutes: number): string {
    const hours = Math.floor(minutes / 60);
    const remaining = minutes % 60;
    return `${hours}h ${remaining}m`;
  }

  protected handleEmployeeFilter(value: string): void {
    this.employeeFilter.set(value ? Number(value) : undefined);
    this.loadRecords();
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  protected dismissNotice(): void {
    this.noticeMessage.set('');
  }
}
