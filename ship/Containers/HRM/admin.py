"""
HRM Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from decimal import Decimal
from .models import (
    EmployeeProfile, PayrollPeriod, PayrollRecord,
    LeaveType, LeaveRequest, Attendance, Benefit, EWARequest
)


class PayrollRecordInline(admin.TabularInline):
    """Inline for PayrollRecord in PayrollPeriod admin"""
    model = PayrollRecord
    extra = 0
    fields = ['employee', 'gross_salary', 'net_salary', 'status']
    readonly_fields = ['gross_salary', 'net_salary']


class LeaveRequestInline(admin.TabularInline):
    """Inline for LeaveRequest in EmployeeProfile admin"""
    model = LeaveRequest
    extra = 0
    fields = ['leave_type', 'start_date', 'end_date', 'status']
    readonly_fields = []


class BenefitInline(admin.TabularInline):
    """Inline for Benefit in EmployeeProfile admin"""
    model = Benefit
    extra = 0
    fields = ['benefit_type', 'name', 'amount', 'assigned_date', 'is_converted_to_fund']
    readonly_fields = []


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'employee_code_display', 'department_display', 'position_display', 'employment_status_badge', 'total_salary_display', 'base_salary_display', 'created_at']
    list_filter = ['employment_status', 'contract_type', 'tenant', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name', 'user__employee_code', 'department_code']
    readonly_fields = ['id', 'total_salary', 'available_ewa', 'remaining_welfare', 'created_at', 'updated_at']
    inlines = [LeaveRequestInline, BenefitInline]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات کارمند'), {
            'fields': ('user', 'tenant')
        }),
        (_('اطلاعات استخدام'), {
            'fields': ('contract_type', 'employment_status', 'contract_start_date', 'contract_end_date', 'manager', 'department_code', 'cost_center')
        }),
        (_('حقوق و مزایا'), {
            'fields': ('base_salary', 'housing_allowance', 'transportation_allowance', 'food_allowance', 'total_salary')
        }),
        (_('تنظیمات EWA'), {
            'fields': ('ewa_limit_percentage', 'ewa_used_this_month', 'available_ewa'),
            'classes': ('collapse',)
        }),
        (_('رفاهیات'), {
            'fields': ('annual_welfare_budget', 'welfare_used', 'remaining_welfare'),
            'classes': ('collapse',)
        }),
        (_('بیمه و مالیات'), {
            'fields': ('insurance_number', 'tax_exemption_code'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_link(self, obj):
        if obj.user:
            url = reverse('admin:Core_user_change', args=[obj.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.user.get_full_name())
        return '-'
    user_link.short_description = _('کاربر')
    user_link.admin_order_field = 'user__first_name'
    
    def employee_code_display(self, obj):
        return obj.user.employee_code if obj.user and obj.user.employee_code else '-'
    employee_code_display.short_description = _('کد پرسنلی')
    
    def department_display(self, obj):
        return obj.user.department if obj.user and obj.user.department else (obj.department_code if obj.department_code else '-')
    department_display.short_description = _('واحد سازمانی')
    
    def position_display(self, obj):
        return obj.user.job_title if obj.user and obj.user.job_title else '-'
    position_display.short_description = _('عنوان شغلی')
    
    def employment_status_badge(self, obj):
        colors = {
            'active': 'green',
            'on_leave': 'orange',
            'suspended': 'red',
            'terminated': 'darkred'
        }
        color = colors.get(obj.employment_status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_employment_status_display()
        )
    employment_status_badge.short_description = _('وضعیت')
    
    def base_salary_display(self, obj):
        return format_html('{:,.0f}', obj.base_salary)
    base_salary_display.short_description = _('حقوق پایه')
    base_salary_display.admin_order_field = 'base_salary'
    
    def total_salary_display(self, obj):
        return format_html('<strong style="color: green;">{:,.0f}</strong>', obj.total_salary)
    total_salary_display.short_description = _('حقوق کل')


@admin.register(PayrollPeriod)
class PayrollPeriodAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'period_display', 'is_finalized_badge', 'record_count', 'start_date', 'end_date', 'finalized_at']
    list_filter = ['is_finalized', 'year', 'month', 'tenant', 'created_at']
    search_fields = ['tenant__name', 'tenant__slug']
    readonly_fields = ['id', 'finalized_at', 'created_at', 'updated_at']
    inlines = [PayrollRecordInline]
    date_hierarchy = 'start_date'
    ordering = ['-year', '-month']
    
    fieldsets = (
        (_('اطلاعات دوره'), {
            'fields': ('tenant', 'year', 'month', 'start_date', 'end_date')
        }),
        (_('نهایی‌سازی'), {
            'fields': ('is_finalized', 'finalized_at', 'finalized_by')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def period_display(self, obj):
        return format_html('<strong>{}/{:02d}</strong>', obj.year, obj.month)
    period_display.short_description = _('دوره')
    
    def is_finalized_badge(self, obj):
        if obj.is_finalized:
            return format_html(
                '<span style="background-color: green; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">نهایی شده</span>'
            )
        return format_html(
            '<span style="background-color: orange; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">در انتظار</span>'
        )
    is_finalized_badge.short_description = _('وضعیت')
    
    def record_count(self, obj):
        count = obj.records.count()
        return format_html('<strong>{}</strong>', count)
    record_count.short_description = _('تعداد فیش‌ها')


@admin.register(PayrollRecord)
class PayrollRecordAdmin(admin.ModelAdmin):
    list_display = ['employee_link', 'period_link', 'gross_salary_display', 'deductions_display', 'net_salary_display', 'status_badge', 'paid_at']
    list_filter = ['status', 'period', 'created_at']
    search_fields = ['employee__user__phone_number', 'employee__user__first_name', 'employee__user__last_name', 'payment_reference']
    readonly_fields = ['id', 'gross_salary', 'total_deductions', 'net_salary', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-period__year', '-period__month']
    
    fieldsets = (
        (_('اطلاعات فیش حقوقی'), {
            'fields': ('period', 'employee', 'status')
        }),
        (_('درآمدها'), {
            'fields': ('base_salary', 'housing_allowance', 'transportation_allowance', 'food_allowance', 'overtime', 'bonus', 'commission', 'other_earnings', 'gross_salary')
        }),
        (_('کسورات'), {
            'fields': ('insurance_deduction', 'tax_deduction', 'loan_deduction', 'ewa_deduction', 'other_deductions', 'total_deductions')
        }),
        (_('خلاصه'), {
            'fields': ('net_salary',)
        }),
        (_('روزهای کاری'), {
            'fields': ('work_days', 'absent_days', 'leave_days', 'overtime_hours'),
            'classes': ('collapse',)
        }),
        (_('پرداخت'), {
            'fields': ('paid_at', 'payment_reference'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def employee_link(self, obj):
        if obj.employee and obj.employee.user:
            url = reverse('admin:Core_user_change', args=[obj.employee.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.employee.user.get_full_name())
        return '-'
    employee_link.short_description = _('کارمند')
    
    def period_link(self, obj):
        if obj.period:
            url = reverse('admin:HRM_payrollperiod_change', args=[obj.period.pk])
            return format_html('<a href="{}">{}/{:02d}</a>', url, obj.period.year, obj.period.month)
        return '-'
    period_link.short_description = _('دوره')
    
    def gross_salary_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.gross_salary)
    gross_salary_display.short_description = _('ناخالص')
    gross_salary_display.admin_order_field = 'gross_salary'
    
    def deductions_display(self, obj):
        return format_html('<span style="color: red;">{:,.0f}</span>', obj.total_deductions)
    deductions_display.short_description = _('کسورات')
    
    def net_salary_display(self, obj):
        return format_html('<strong style="color: green;">{:,.0f}</strong>', obj.net_salary)
    net_salary_display.short_description = _('خالص')
    net_salary_display.admin_order_field = 'net_salary'
    
    def status_badge(self, obj):
        colors = {
            'pending': 'gray',
            'approved': 'blue',
            'paid': 'green',
            'cancelled': 'red'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'tenant', 'annual_limit', 'is_paid_badge', 'requires_approval', 'can_be_hourly', 'created_at']
    list_filter = ['is_paid', 'requires_approval', 'can_be_hourly', 'tenant', 'created_at']
    search_fields = ['name', 'name_en']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات نوع مرخصی'), {
            'fields': ('tenant', 'name', 'name_en', 'description')
        }),
        (_('تنظیمات'), {
            'fields': ('annual_limit', 'is_paid', 'requires_approval', 'can_be_hourly')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_paid_badge(self, obj):
        if obj.is_paid:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_paid_badge.short_description = _('با حقوق')


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ['employee_link', 'leave_type', 'start_date', 'end_date', 'duration_days', 'status_badge', 'approved_by', 'created_at']
    list_filter = ['status', 'leave_type', 'is_hourly', 'created_at']
    search_fields = ['employee__user__phone_number', 'employee__user__first_name', 'employee__user__last_name', 'reason']
    readonly_fields = ['id', 'duration_days', 'created_at', 'updated_at']
    date_hierarchy = 'start_date'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات درخواست'), {
            'fields': ('employee', 'leave_type', 'status')
        }),
        (_('زمان‌بندی'), {
            'fields': ('start_date', 'end_date', 'start_time', 'end_time', 'is_hourly', 'duration_days')
        }),
        (_('توضیحات'), {
            'fields': ('reason',)
        }),
        (_('تایید'), {
            'fields': ('approved_by', 'approved_at', 'rejection_reason'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def employee_link(self, obj):
        if obj.employee and obj.employee.user:
            url = reverse('admin:Core_user_change', args=[obj.employee.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.employee.user.get_full_name())
        return '-'
    employee_link.short_description = _('کارمند')
    
    def duration_days(self, obj):
        return obj.duration_days
    duration_days.short_description = _('مدت (روز)')
    
    def status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'approved': 'green',
            'rejected': 'red',
            'cancelled': 'gray'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee_link', 'date', 'check_in', 'check_out', 'work_hours_display', 'status_badge']
    list_filter = ['status', 'date', 'created_at']
    search_fields = ['employee__user__phone_number', 'employee__user__first_name', 'employee__user__last_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'date'
    ordering = ['-date']
    
    fieldsets = (
        (_('اطلاعات حضور و غیاب'), {
            'fields': ('employee', 'date', 'status')
        }),
        (_('زمان‌بندی'), {
            'fields': ('check_in', 'check_out', 'work_hours', 'overtime_hours')
        }),
        (_('یادداشت'), {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def employee_link(self, obj):
        if obj.employee and obj.employee.user:
            url = reverse('admin:Core_user_change', args=[obj.employee.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.employee.user.get_full_name())
        return '-'
    employee_link.short_description = _('کارمند')
    
    def work_hours_display(self, obj):
        return format_html('{:.2f} ساعت', obj.work_hours)
    work_hours_display.short_description = _('ساعات کاری')
    
    def status_badge(self, obj):
        colors = {
            'present': 'green',
            'absent': 'red',
            'late': 'orange',
            'early_leave': 'yellow',
            'on_leave': 'blue',
            'holiday': 'purple'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(Benefit)
class BenefitAdmin(admin.ModelAdmin):
    list_display = ['employee_link', 'benefit_type', 'name', 'amount_display', 'assigned_date', 'expiry_date', 'is_converted_to_fund_badge']
    list_filter = ['benefit_type', 'is_converted_to_fund', 'assigned_date']
    search_fields = ['employee__user__phone_number', 'employee__user__first_name', 'name', 'fund_reference']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'assigned_date'
    ordering = ['-assigned_date']
    
    fieldsets = (
        (_('اطلاعات مزایا'), {
            'fields': ('employee', 'benefit_type', 'name')
        }),
        (_('مبالغ و تاریخ'), {
            'fields': ('amount', 'assigned_date', 'expiry_date')
        }),
        (_('تبدیل به صندوق'), {
            'fields': ('is_converted_to_fund', 'fund_reference'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def employee_link(self, obj):
        if obj.employee and obj.employee.user:
            url = reverse('admin:Core_user_change', args=[obj.employee.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.employee.user.get_full_name())
        return '-'
    employee_link.short_description = _('کارمند')
    
    def amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.amount)
    amount_display.short_description = _('مبلغ')
    amount_display.admin_order_field = 'amount'
    
    def is_converted_to_fund_badge(self, obj):
        if obj.is_converted_to_fund:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: gray;">✗</span>')
    is_converted_to_fund_badge.short_description = _('تبدیل شده')


@admin.register(EWARequest)
class EWARequestAdmin(admin.ModelAdmin):
    list_display = ['employee_link', 'amount_display', 'fee_amount_display', 'net_amount_display', 'ewa_type', 'status_badge', 'created_at']
    list_filter = ['status', 'ewa_type', 'repay_in_next_payroll', 'created_at']
    search_fields = ['employee__user__phone_number', 'employee__user__first_name', 'payment_reference']
    readonly_fields = ['id', 'fee_amount', 'net_amount', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات درخواست'), {
            'fields': ('employee', 'amount', 'ewa_type', 'status')
        }),
        (_('مبالغ'), {
            'fields': ('fee_amount', 'net_amount')
        }),
        (_('تایید'), {
            'fields': ('approved_by', 'second_approver', 'approved_at', 'rejection_reason'),
            'classes': ('collapse',)
        }),
        (_('پرداخت'), {
            'fields': ('paid_at', 'payment_reference'),
            'classes': ('collapse',)
        }),
        (_('بازپرداخت'), {
            'fields': ('repay_in_next_payroll', 'repaid_at'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def employee_link(self, obj):
        if obj.employee and obj.employee.user:
            url = reverse('admin:Core_user_change', args=[obj.employee.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.employee.user.get_full_name())
        return '-'
    employee_link.short_description = _('کارمند')
    
    def amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.amount)
    amount_display.short_description = _('مبلغ درخواستی')
    amount_display.admin_order_field = 'amount'
    
    def fee_amount_display(self, obj):
        if obj.fee_amount > 0:
            return format_html('<span style="color: orange;">{:,.0f}</span>', obj.fee_amount)
        return '-'
    fee_amount_display.short_description = _('کارمزد')
    
    def net_amount_display(self, obj):
        return format_html('<strong style="color: green;">{:,.0f}</strong>', obj.net_amount)
    net_amount_display.short_description = _('مبلغ خالص')
    
    def status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'approved': 'blue',
            'paid': 'green',
            'rejected': 'red',
            'cancelled': 'gray'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')
