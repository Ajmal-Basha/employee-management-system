import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { forkJoin } from 'rxjs';
import {
  AttendanceStatistic,
  DashboardSummary,
  DepartmentStatistic,
} from '../../../core/models/dashboard';
import { Dashboard } from '../../../core/services/dashboard';
import { Auth } from '../../../core/services/auth';
import { AlertMessage } from '../../../shared/components/alert-message/alert-message';
import {
  BarChart,
  ChartItem,
} from '../../../shared/components/bar-chart/bar-chart';
import { LoadingIndicator } from '../../../shared/components/loading-indicator/loading-indicator';
import { PageHeader } from '../../../shared/components/page-header/page-header';
import { SummaryCard } from '../../../shared/components/summary-card/summary-card';

@Component({
  imports: [
    AlertMessage,
    BarChart,
    LoadingIndicator,
    PageHeader,
    SummaryCard,
  ],
  selector: 'app-dashboard-page',
  styleUrl: './dashboard-page.css',
  templateUrl: './dashboard-page.html',
})
export class DashboardPage implements OnInit {
  private readonly dashboard = inject(Dashboard);
  private readonly auth = inject(Auth);
  protected readonly greeting = computed(() => {
    const fullName = this.auth.currentUser()?.full_name.trim();
    const firstName = fullName?.split(/\s+/)[0];
    return firstName
      ? `Welcome to WorkHive, ${firstName}`
      : 'Welcome to WorkHive';
  });
  protected readonly todayLabel = new Intl.DateTimeFormat('en', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
  }).format(new Date());

  protected readonly summary = signal<DashboardSummary | null>(null);
  protected readonly summaryLoading = signal(true);
  protected readonly summaryError = signal('');
  protected readonly attendance = signal<readonly AttendanceStatistic[]>([]);
  protected readonly departments = signal<readonly DepartmentStatistic[]>([]);
  protected readonly chartLoading = signal(true);
  protected readonly chartError = signal('');

  ngOnInit(): void {
    this.loadSummary();
    this.loadChartData();
  }

  protected loadSummary(): void {
    this.summaryLoading.set(true);
    this.summaryError.set('');

    this.dashboard.getSummary().subscribe({
      next: (summary) => {
        this.summary.set(summary);
        this.summaryLoading.set(false);
      },
      error: () => {
        this.summary.set(null);
        this.summaryLoading.set(false);
        this.summaryError.set(
          'Dashboard summary could not be loaded. Please try again.',
        );
      },
    });
  }

  protected loadChartData(): void {
    this.chartLoading.set(true);
    this.chartError.set('');

    forkJoin({
      attendance: this.dashboard.getAttendance(),
      departments: this.dashboard.getDepartmentStatistics(),
    }).subscribe({
      next: ({ attendance, departments }) => {
        this.attendance.set(attendance);
        this.departments.set(departments);
        this.chartLoading.set(false);
      },
      error: () => {
        this.attendance.set([]);
        this.departments.set([]);
        this.chartLoading.set(false);
        this.chartError.set(
          'Dashboard charts could not be loaded. Please try again.',
        );
      },
    });
  }

  protected readonly attendanceChartItems = computed<readonly ChartItem[]>(
    () =>
      this.attendance().map((statistic) => ({
        label: statistic.date,
        values: [
          { label: 'Present', value: statistic.present, color: '#2563eb' },
          { label: 'Absent', value: statistic.absent, color: '#ef4444' },
          { label: 'On leave', value: statistic.on_leave, color: '#f59e0b' },
        ],
      })),
  );

  protected readonly departmentChartItems = computed<readonly ChartItem[]>(
    () =>
      this.departments().map((statistic) => ({
        label: statistic.department,
        values: [
          {
            label: 'Employees',
            value: statistic.employee_count,
            color: '#2563eb',
          },
        ],
      })),
  );

  protected dismissSummaryError(): void {
    this.summaryError.set('');
  }

  protected dismissChartError(): void {
    this.chartError.set('');
  }
}
