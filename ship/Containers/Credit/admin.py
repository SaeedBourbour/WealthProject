"""
Credit Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from decimal import Decimal
from .models import (
    CreditScore, CreditLine, CreditCollateral,
    CreditTransaction, Loan, LoanInstallment
)


class CreditCollateralInline(admin.TabularInline):
    """Inline for CreditCollateral in CreditLine admin"""
    model = CreditCollateral
    extra = 0
    fields = ['collateral_type', 'current_value', 'ltv_ratio', 'credit_value', 'is_locked']
    readonly_fields = ['credit_value']


class CreditTransactionInline(admin.TabularInline):
    """Inline for CreditTransaction in CreditLine admin"""
    model = CreditTransaction
    extra = 0
    fields = ['transaction_type', 'amount', 'status', 'created_at']
    readonly_fields = ['created_at']


@admin.register(CreditScore)
class CreditScoreAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'score_display', 'score_grade', 'risk_level_badge', 'debt_to_income_ratio', 'total_assets_display', 'last_calculated_at']
    list_filter = ['risk_level', 'score_grade', 'last_calculated_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'score', 'score_grade', 'debt_to_income_ratio', 'total_assets', 'total_debt', 'last_calculated_at', 'created_at', 'updated_at']
    ordering = ['-score']
    
    fieldsets = (
        (_('اطلاعات کاربر'), {
            'fields': ('user',)
        }),
        (_('نمره کلی'), {
            'fields': ('score', 'score_grade', 'risk_level', 'last_calculated_at')
        }),
        (_('اجزای نمره'), {
            'fields': ('portfolio_score', 'salary_score', 'payment_history_score', 'debt_ratio_score'),
            'classes': ('collapse',)
        }),
        (_('شاخص‌های مالی'), {
            'fields': ('total_assets', 'total_monthly_income', 'total_debt', 'debt_to_income_ratio')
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
    user_link.admin_order_field = 'user'
    
    def score_display(self, obj):
        color = 'green' if obj.score >= 700 else 'orange' if obj.score >= 500 else 'red'
        return format_html('<strong style="color: {}; font-size: 16px;">{}</strong>', color, obj.score)
    score_display.short_description = _('نمره')
    score_display.admin_order_field = 'score'
    
    def risk_level_badge(self, obj):
        colors = {
            'very_low': 'green',
            'low': 'lightgreen',
            'medium': 'orange',
            'high': 'red',
            'very_high': 'darkred'
        }
        color = colors.get(obj.risk_level, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_risk_level_display()
        )
    risk_level_badge.short_description = _('سطح ریسک')
    
    def total_assets_display(self, obj):
        return format_html('{:,.0f}', obj.total_assets)
    total_assets_display.short_description = _('کل دارایی‌ها')


@admin.register(CreditLine)
class CreditLineAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'credit_type', 'total_limit_display', 'used_amount_display', 'available_amount_display', 'ltv_display', 'status', 'created_at']
    list_filter = ['credit_type', 'status', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'available_amount', 'current_ltv', 'created_at', 'updated_at']
    inlines = [CreditCollateralInline, CreditTransactionInline]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات خط اعتباری'), {
            'fields': ('user', 'tenant', 'credit_type', 'status')
        }),
        (_('محدودیت‌های اعتباری'), {
            'fields': ('total_limit', 'used_amount', 'available_amount')
        }),
        (_('وثیقه'), {
            'fields': ('collateral_value', 'current_ltv', 'max_ltv', 'margin_call_threshold', 'liquidation_threshold')
        }),
        (_('نرخ و محدودیت‌ها'), {
            'fields': ('interest_rate', 'daily_limit', 'monthly_limit'),
            'classes': ('collapse',)
        }),
        (_('فعال‌سازی'), {
            'fields': ('activated_at', 'expires_at'),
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
    user_link.admin_order_field = 'user'
    
    def total_limit_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.total_limit)
    total_limit_display.short_description = _('سقف کل')
    total_limit_display.admin_order_field = 'total_limit'
    
    def used_amount_display(self, obj):
        return format_html('<span style="color: red;">{:,.0f}</span>', obj.used_amount)
    used_amount_display.short_description = _('استفاده شده')
    used_amount_display.admin_order_field = 'used_amount'
    
    def available_amount_display(self, obj):
        available = obj.total_limit - obj.used_amount
        color = 'green' if available > 0 else 'red'
        return format_html('<strong style="color: {};">{:,.0f}</strong>', color, available)
    available_amount_display.short_description = _('قابل استفاده')
    
    def ltv_display(self, obj):
        color = 'green' if obj.current_ltv < 50 else 'orange' if obj.current_ltv < 80 else 'red'
        return format_html('<span style="color: {};">{:.2f}%</span>', color, obj.current_ltv)
    ltv_display.short_description = _('LTV')


@admin.register(CreditCollateral)
class CreditCollateralAdmin(admin.ModelAdmin):
    list_display = ['credit_line_link', 'collateral_type', 'current_value_display', 'ltv_ratio', 'credit_value_display', 'is_locked', 'created_at']
    list_filter = ['collateral_type', 'is_locked', 'created_at']
    search_fields = ['credit_line__user__phone_number', 'credit_line__user__first_name']
    readonly_fields = ['id', 'credit_value', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات وثیقه'), {
            'fields': ('credit_line', 'collateral_type', 'holding_id')
        }),
        (_('ارزش‌گذاری'), {
            'fields': ('original_value', 'current_value', 'ltv_ratio', 'credit_value')
        }),
        (_('وضعیت'), {
            'fields': ('is_locked', 'locked_at')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def credit_line_link(self, obj):
        if obj.credit_line:
            url = reverse('admin:Credit_creditline_change', args=[obj.credit_line.pk])
            return format_html('<a href="{}">{}</a>', url, str(obj.credit_line))
        return '-'
    credit_line_link.short_description = _('خط اعتباری')
    
    def current_value_display(self, obj):
        return format_html('{:,.0f}', obj.current_value)
    current_value_display.short_description = _('ارزش فعلی')
    
    def credit_value_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.credit_value)
    credit_value_display.short_description = _('ارزش اعتباری')


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    list_display = ['credit_line_link', 'transaction_type', 'amount_display', 'status', 'reference_number', 'created_at']
    list_filter = ['transaction_type', 'status', 'created_at']
    search_fields = ['credit_line__user__phone_number', 'reference_number', 'merchant_name']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'reference_number', 'balance_before', 'balance_after', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات تراکنش'), {
            'fields': ('credit_line', 'transaction_type', 'status', 'reference_number')
        }),
        (_('مبالغ'), {
            'fields': ('amount', 'balance_before', 'balance_after')
        }),
        (_('اطلاعات مرتبط'), {
            'fields': ('merchant_name', 'merchant_id', 'description'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def credit_line_link(self, obj):
        if obj.credit_line:
            url = reverse('admin:Credit_creditline_change', args=[obj.credit_line.pk])
            return format_html('<a href="{}">{}</a>', url, str(obj.credit_line))
        return '-'
    credit_line_link.short_description = _('خط اعتباری')
    
    def amount_display(self, obj):
        color = 'green' if obj.transaction_type == 'repayment' else 'red'
        return format_html('<strong style="color: {};">{:,.0f}</strong>', color, obj.amount)
    amount_display.short_description = _('مبلغ')
    amount_display.admin_order_field = 'amount'


class LoanInstallmentInline(admin.TabularInline):
    """Inline for LoanInstallment in Loan admin"""
    model = LoanInstallment
    extra = 0
    fields = ['installment_number', 'due_date', 'total_amount', 'paid_amount', 'status']
    readonly_fields = ['total_amount']


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'loan_type', 'principal_amount_display', 'remaining_balance_display', 'installment_progress', 'status', 'created_at']
    list_filter = ['loan_type', 'status', 'deduct_from_salary', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'remaining_balance', 'total_paid', 'paid_installments', 'created_at', 'updated_at']
    inlines = [LoanInstallmentInline]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات وام'), {
            'fields': ('user', 'tenant', 'loan_type', 'status')
        }),
        (_('جزئیات وام'), {
            'fields': ('principal_amount', 'interest_rate', 'term_months', 'total_interest', 'total_payable', 'monthly_installment')
        }),
        (_('پیشرفت پرداخت'), {
            'fields': ('paid_installments', 'total_paid', 'remaining_balance')
        }),
        (_('تاریخ‌ها'), {
            'fields': ('application_date', 'approval_date', 'disbursement_date', 'first_installment_date', 'maturity_date')
        }),
        (_('تایید'), {
            'fields': ('approved_by', 'deduct_from_salary'),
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
    user_link.admin_order_field = 'user'
    
    def principal_amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.principal_amount)
    principal_amount_display.short_description = _('مبلغ اصل')
    principal_amount_display.admin_order_field = 'principal_amount'
    
    def remaining_balance_display(self, obj):
        return format_html('<span style="color: red;">{:,.0f}</span>', obj.remaining_balance)
    remaining_balance_display.short_description = _('مانده')
    
    def installment_progress(self, obj):
        if obj.term_months > 0:
            percentage = (obj.paid_installments / obj.term_months) * 100
            return format_html('{} / {} ({:.1f}%)', obj.paid_installments, obj.term_months, percentage)
        return '-'
    installment_progress.short_description = _('پیشرفت')


@admin.register(LoanInstallment)
class LoanInstallmentAdmin(admin.ModelAdmin):
    list_display = ['loan_link', 'installment_number', 'due_date', 'total_amount_display', 'paid_amount_display', 'status_badge', 'late_fee_display']
    list_filter = ['status', 'due_date', 'created_at']
    search_fields = ['loan__user__phone_number', 'payment_reference']
    date_hierarchy = 'due_date'
    readonly_fields = ['id', 'principal_amount', 'interest_amount', 'total_amount', 'created_at', 'updated_at']
    ordering = ['loan', 'installment_number']
    
    fieldsets = (
        (_('اطلاعات قسط'), {
            'fields': ('loan', 'installment_number', 'due_date', 'status')
        }),
        (_('مبالغ'), {
            'fields': ('principal_amount', 'interest_amount', 'total_amount', 'paid_amount', 'late_fee')
        }),
        (_('پرداخت'), {
            'fields': ('paid_date', 'payment_reference')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def loan_link(self, obj):
        if obj.loan:
            url = reverse('admin:Credit_loan_change', args=[obj.loan.pk])
            return format_html('<a href="{}">{}</a>', url, str(obj.loan))
        return '-'
    loan_link.short_description = _('وام')
    
    def total_amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.total_amount)
    total_amount_display.short_description = _('جمع')
    
    def paid_amount_display(self, obj):
        if obj.paid_amount >= obj.total_amount:
            return format_html('<span style="color: green;">{:,.0f}</span>', obj.paid_amount)
        elif obj.paid_amount > 0:
            return format_html('<span style="color: orange;">{:,.0f}</span>', obj.paid_amount)
        return format_html('<span style="color: red;">{:,.0f}</span>', obj.paid_amount)
    paid_amount_display.short_description = _('پرداخت شده')
    
    def status_badge(self, obj):
        colors = {
            'pending': 'gray',
            'paid': 'green',
            'overdue': 'red',
            'partially_paid': 'orange'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')
    
    def late_fee_display(self, obj):
        if obj.late_fee > 0:
            return format_html('<span style="color: red;">{:,.0f}</span>', obj.late_fee)
        return '-'
    late_fee_display.short_description = _('جریمه')
