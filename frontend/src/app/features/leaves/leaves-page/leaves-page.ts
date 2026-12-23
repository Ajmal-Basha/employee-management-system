import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { LeaveRequest, LeaveRequestCreate, LeaveStatus, LeaveType } from '../../../core/models/leave';
import { LeaveService } from '../../../core/services/leave';
import { Auth } from '../../../core/services/auth';
import { PageHeader } from '../../../shared/components/page-header/page-header';
import { StatusBadge } from '../../../shared/components/status-badge/status-badge';
import {
  FilterOption,
  SearchFilterToolbar,
} from '../../../shared/components/search-filter-toolbar/search-filter-toolbar';

@Component({
  imports: [FormsModule, PageHeader, StatusBadge, SearchFilterToolbar],
  selector: 'app-leaves-page',
  styleUrl: './leaves-page.css',
  templateUrl: './leaves-page.html',
})
export class LeavesPage implements OnInit {
  private readonly leaveService = inject(LeaveService);
  private readonly authService = inject(Auth);

  protected readonly requests = signal<readonly LeaveRequest[]>([]);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');
  protected readonly noticeMessage = signal('');
  protected readonly canManage = signal(false);
  protected readonly showForm = signal(false);
  protected readonly reviewNotes = signal('');
  protected readonly statusFilter = signal<LeaveStatus | ''>('');
  protected readonly statusOptions: readonly FilterOption[] = [
    { value: 'pending', label: 'Pending' },
    { value: 'approved', label: 'Approved' },
    { value: 'rejected', label: 'Rejected' },
    { value: 'cancelled', label: 'Cancelled' },
  ];

  protected readonly form: LeaveRequestCreate = {
    leave_type: 'casual',
    start_date: '',
    end_date: '',
    reason: '',
  };

  ngOnInit(): void {
    this.canManage.set(
      this.authService.currentUser()?.role === 'admin' ||
      this.authService.currentUser()?.role === 'hr',
    );
    this.load();
  }

  protected load(): void {
    this.loading.set(true);
    this.errorMessage.set('');
    const observable = this.canManage()
      ? this.leaveService.list({
          page: 1,
          page_size: 100,
          ...(this.statusFilter()
            ? { leave_status: this.statusFilter() as LeaveStatus }
            : {}),
        })
      : this.leaveService.listMy({
          page: 1,
          page_size: 100,
          ...(this.statusFilter()
            ? { leave_status: this.statusFilter() as LeaveStatus }
            : {}),
        });
    observable.subscribe({
      next: (response) => {
        this.requests.set(response.items);
        this.loading.set(false);
      },
      error: () => {
        this.loading.set(false);
        this.errorMessage.set('Leave requests could not be loaded.');
      },
    });
  }

  protected submit(): void {
    this.errorMessage.set('');
    this.leaveService.create(this.form).subscribe({
      next: () => {
        this.noticeMessage.set('Leave request submitted successfully.');
        this.showForm.set(false);
        this.resetForm();
        this.load();
      },
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Leave request could not be submitted.'),
    });
  }

  protected approve(request: LeaveRequest): void {
    this.leaveService.approve(request.id, this.reviewNotes()).subscribe({
      next: () => {
        this.noticeMessage.set('Leave request approved.');
        this.reviewNotes.set('');
        this.load();
      },
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Leave request could not be approved.'),
    });
  }

  protected reject(request: LeaveRequest): void {
    this.leaveService.reject(request.id, this.reviewNotes()).subscribe({
      next: () => {
        this.noticeMessage.set('Leave request rejected.');
        this.reviewNotes.set('');
        this.load();
      },
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Leave request could not be rejected.'),
    });
  }

  protected cancel(request: LeaveRequest): void {
    this.leaveService.cancel(request.id).subscribe({
      next: () => {
        this.noticeMessage.set('Leave request cancelled.');
        this.load();
      },
      error: (error) => this.errorMessage.set(error.error?.detail ?? 'Leave request could not be cancelled.'),
    });
  }

  protected setLeaveType(value: LeaveType): void {
    this.form.leave_type = value;
  }

  protected setStatus(value: LeaveStatus | ''): void {
    this.statusFilter.set(value);
    this.load();
  }

  protected handleStatusFilter(value: string): void {
    this.setStatus(value ? value as LeaveStatus : '');
  }

  protected dismissError(): void {
    this.errorMessage.set('');
  }

  protected dismissNotice(): void {
    this.noticeMessage.set('');
  }

  private resetForm(): void {
    this.form.leave_type = 'casual';
    this.form.start_date = '';
    this.form.end_date = '';
    this.form.reason = '';
  }
}
