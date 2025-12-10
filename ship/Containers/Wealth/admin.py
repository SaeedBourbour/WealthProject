"""
Wealth Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from decimal import Decimal
from .models import (
    AssetClass, Fund, NAVHistory, Portfolio, 
    Holding, Transaction, SavingGoal
)


class HoldingInline(admin.TabularInline):
    """Inline for Holding in Portfolio admin"""
    model = Holding
    extra = 0
    fields = ['fund', 'units', 'current_value', 'profit_loss', 'is_collateral']
    readonly_fields = ['current_value', 'profit_loss']


class TransactionInline(admin.TabularInline):
    """Inline for Transaction in Portfolio admin"""
    model = Transaction
    extra = 0
    fields = ['fund', 'transaction_type', 'amount', 'status', 'created_at']
    readonly_fields = ['created_at']


class SavingGoalInline(admin.TabularInline):
    """Inline for SavingGoal in Portfolio admin"""
    model = SavingGoal
    extra = 0
    fields = ['name', 'target_amount', 'current_amount', 'target_date', 'status']
    readonly_fields = []


@admin.register(AssetClass)
class AssetClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'asset_type', 'risk_level', 'ltv_ratio_display', 'volatility_display', 'is_active_badge', 'fund_count', 'created_at']
    list_filter = ['asset_type', 'risk_level', 'is_active', 'created_at']
    search_fields = ['name', 'name_en', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات طبقه دارایی'), {
            'fields': ('name', 'name_en', 'asset_type', 'description', 'icon')
        }),
        (_('ریسک و LTV'), {
            'fields': ('risk_level', 'ltv_ratio', 'volatility')
        }),
        (_('وضعیت'), {
            'fields': ('is_active',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def ltv_ratio_display(self, obj):
        return format_html('<strong>{:.2%}</strong>', obj.ltv_ratio / 100)
    ltv_ratio_display.short_description = _('LTV')
    
    def volatility_display(self, obj):
        return format_html('{:.2%}', obj.volatility / 100)
    volatility_display.short_description = _('نوسان')
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_active_badge.short_description = _('فعال')
    
    def fund_count(self, obj):
        count = obj.funds.count()
        return format_html('<strong>{}</strong>', count)
    fund_count.short_description = _('تعداد صندوق‌ها')


@admin.register(Fund)
class FundAdmin(admin.ModelAdmin):
    list_display = ['name', 'symbol', 'asset_class', 'current_nav_display', 'total_aum_display', 'daily_return_display', 'status_badge', 'created_at']
    list_filter = ['asset_class', 'status', 'created_at']
    search_fields = ['name', 'name_en', 'symbol', 'fund_manager']
    readonly_fields = ['id', 'current_nav', 'daily_return', 'weekly_return', 'monthly_return', 'yearly_return', 'total_aum', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات صندوق'), {
            'fields': ('name', 'name_en', 'symbol', 'asset_class', 'logo', 'description')
        }),
        (_('مدیریت'), {
            'fields': ('fund_manager', 'inception_date', 'status')
        }),
        (_('NAV'), {
            'fields': ('current_nav', 'nav_date')
        }),
        (_('بازدهی'), {
            'fields': ('daily_return', 'weekly_return', 'monthly_return', 'yearly_return'),
            'classes': ('collapse',)
        }),
        (_('کارمزدها'), {
            'fields': ('management_fee', 'subscription_fee', 'redemption_fee'),
            'classes': ('collapse',)
        }),
        (_('محدودیت‌ها'), {
            'fields': ('min_investment', 'max_investment', 'settlement_days'),
            'classes': ('collapse',)
        }),
        (_('آمار'), {
            'fields': ('total_aum',),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def current_nav_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.current_nav)
    current_nav_display.short_description = _('NAV فعلی')
    current_nav_display.admin_order_field = 'current_nav'
    
    def total_aum_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.total_aum)
    total_aum_display.short_description = _('AUM')
    total_aum_display.admin_order_field = 'total_aum'
    
    def daily_return_display(self, obj):
        color = 'green' if obj.daily_return > 0 else 'red' if obj.daily_return < 0 else 'gray'
        return format_html('<span style="color: {};">{:.2f}%</span>', color, obj.daily_return)
    daily_return_display.short_description = _('بازده روزانه')
    
    def status_badge(self, obj):
        colors = {
            'active': 'green',
            'suspended': 'orange',
            'liquidating': 'red',
            'closed': 'gray'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(NAVHistory)
class NAVHistoryAdmin(admin.ModelAdmin):
    list_display = ['fund', 'date', 'nav_display', 'issue_nav', 'cancel_nav', 'units_outstanding_display']
    list_filter = ['fund', 'date', 'created_at']
    search_fields = ['fund__name', 'fund__symbol']
    date_hierarchy = 'date'
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-date', 'fund']
    
    fieldsets = (
        (_('اطلاعات NAV'), {
            'fields': ('fund', 'date', 'nav', 'issue_nav', 'cancel_nav', 'units_outstanding')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def nav_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.nav)
    nav_display.short_description = _('NAV')
    nav_display.admin_order_field = 'nav'
    
    def units_outstanding_display(self, obj):
        return format_html('{:,.4f}', obj.units_outstanding)
    units_outstanding_display.short_description = _('واحدهای در جریان')


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'total_value_display', 'total_cost_display', 'profit_loss_display', 'available_credit_display', 'risk_score_display', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'total_value', 'total_cost', 'total_profit_loss', 'profit_loss_percentage', 'available_credit', 'used_credit', 'credit_limit', 'risk_score', 'financial_wellness_score', 'last_calculated_at', 'created_at', 'updated_at']
    inlines = [HoldingInline, TransactionInline, SavingGoalInline]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات پرتفوی'), {
            'fields': ('user', 'tenant')
        }),
        (_('ارزش و سود/زیان'), {
            'fields': ('total_value', 'total_cost', 'total_profit_loss', 'profit_loss_percentage')
        }),
        (_('اعتبار'), {
            'fields': ('credit_limit', 'used_credit', 'available_credit')
        }),
        (_('شاخص‌های ریسک'), {
            'fields': ('risk_score', 'financial_wellness_score', 'last_calculated_at'),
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
    
    def total_value_display(self, obj):
        return format_html('<strong style="color: blue;">{:,.0f}</strong>', obj.total_value)
    total_value_display.short_description = _('ارزش کل')
    total_value_display.admin_order_field = 'total_value'
    
    def total_cost_display(self, obj):
        return format_html('{:,.0f}', obj.total_cost)
    total_cost_display.short_description = _('هزینه کل')
    
    def profit_loss_display(self, obj):
        color = 'green' if obj.total_profit_loss > 0 else 'red' if obj.total_profit_loss < 0 else 'gray'
        return format_html('<strong style="color: {};">{:,.0f} ({:.2f}%)</strong>', color, obj.total_profit_loss, obj.profit_loss_percentage)
    profit_loss_display.short_description = _('سود/زیان')
    
    def available_credit_display(self, obj):
        return format_html('<strong style="color: green;">{:,.0f}</strong>', obj.available_credit)
    available_credit_display.short_description = _('اعتبار قابل استفاده')
    
    def risk_score_display(self, obj):
        color = 'green' if obj.risk_score < 3 else 'orange' if obj.risk_score < 4 else 'red'
        return format_html('<span style="color: {}; font-weight: bold;">{:.2f}</span>', color, obj.risk_score)
    risk_score_display.short_description = _('ریسک')


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ['portfolio_link', 'fund', 'units_display', 'average_cost_display', 'current_value_display', 'profit_loss_display', 'is_collateral_badge']
    list_filter = ['fund', 'is_collateral', 'created_at']
    search_fields = ['portfolio__user__phone_number', 'portfolio__user__first_name', 'fund__name', 'fund__symbol']
    readonly_fields = ['id', 'current_value', 'profit_loss', 'profit_loss_percentage', 'created_at', 'updated_at']
    ordering = ['-current_value']
    
    fieldsets = (
        (_('اطلاعات دارایی'), {
            'fields': ('portfolio', 'fund', 'is_collateral')
        }),
        (_('موقعیت'), {
            'fields': ('units', 'average_cost', 'total_cost')
        }),
        (_('ارزش فعلی'), {
            'fields': ('current_value', 'profit_loss', 'profit_loss_percentage')
        }),
        (_('وثیقه'), {
            'fields': ('collateral_amount',),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def portfolio_link(self, obj):
        if obj.portfolio and obj.portfolio.user:
            url = reverse('admin:Core_user_change', args=[obj.portfolio.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.portfolio.user.get_full_name())
        return '-'
    portfolio_link.short_description = _('پرتفوی')
    
    def units_display(self, obj):
        return format_html('{:,.4f}', obj.units)
    units_display.short_description = _('واحدها')
    
    def average_cost_display(self, obj):
        return format_html('{:,.0f}', obj.average_cost)
    average_cost_display.short_description = _('میانگین قیمت')
    
    def current_value_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.current_value)
    current_value_display.short_description = _('ارزش فعلی')
    current_value_display.admin_order_field = 'current_value'
    
    def profit_loss_display(self, obj):
        color = 'green' if obj.profit_loss > 0 else 'red' if obj.profit_loss < 0 else 'gray'
        return format_html('<span style="color: {};">{:,.0f} ({:.2f}%)</span>', color, obj.profit_loss, obj.profit_loss_percentage)
    profit_loss_display.short_description = _('سود/زیان')
    
    def is_collateral_badge(self, obj):
        if obj.is_collateral:
            return format_html('<span style="color: orange;">✓</span>')
        return format_html('<span style="color: gray;">✗</span>')
    is_collateral_badge.short_description = _('وثیقه')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['portfolio_link', 'fund', 'transaction_type', 'amount_display', 'units_display', 'nav_display', 'status_badge', 'created_at']
    list_filter = ['transaction_type', 'status', 'created_at']
    search_fields = ['portfolio__user__phone_number', 'fund__name', 'fund__symbol', 'reference_number', 'external_reference']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'reference_number', 'external_reference', 'settled_at', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات تراکنش'), {
            'fields': ('portfolio', 'fund', 'transaction_type', 'status', 'reference_number', 'external_reference')
        }),
        (_('مبالغ'), {
            'fields': ('amount', 'units', 'nav', 'fee_amount', 'net_amount')
        }),
        (_('تسویه'), {
            'fields': ('settlement_date', 'settled_at'),
            'classes': ('collapse',)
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
    
    def portfolio_link(self, obj):
        if obj.portfolio and obj.portfolio.user:
            url = reverse('admin:Core_user_change', args=[obj.portfolio.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.portfolio.user.get_full_name())
        return '-'
    portfolio_link.short_description = _('پرتفوی')
    
    def amount_display(self, obj):
        color = 'green' if obj.transaction_type in ['buy', 'subscribe', 'transfer_in', 'welfare_convert'] else 'red'
        return format_html('<strong style="color: {};">{:,.0f}</strong>', color, obj.amount)
    amount_display.short_description = _('مبلغ')
    amount_display.admin_order_field = 'amount'
    
    def units_display(self, obj):
        if obj.units:
            return format_html('{:,.4f}', obj.units)
        return '-'
    units_display.short_description = _('واحدها')
    
    def nav_display(self, obj):
        if obj.nav:
            return format_html('{:,.0f}', obj.nav)
        return '-'
    nav_display.short_description = _('NAV')
    
    def status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'processing': 'blue',
            'completed': 'green',
            'failed': 'red',
            'cancelled': 'gray'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(SavingGoal)
class SavingGoalAdmin(admin.ModelAdmin):
    list_display = ['portfolio_user', 'name', 'target_amount_display', 'current_amount_display', 'progress_display', 'target_date', 'status_badge']
    list_filter = ['status', 'auto_save_enabled', 'target_date', 'created_at']
    search_fields = ['portfolio__user__phone_number', 'portfolio__user__first_name', 'name', 'description']
    readonly_fields = ['id', 'progress_percentage', 'created_at', 'updated_at']
    date_hierarchy = 'target_date'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات هدف'), {
            'fields': ('portfolio', 'name', 'description', 'icon', 'target_fund', 'status')
        }),
        (_('مبالغ و تاریخ'), {
            'fields': ('target_amount', 'current_amount', 'target_date', 'progress_percentage')
        }),
        (_('پس‌انداز خودکار'), {
            'fields': ('auto_save_enabled', 'auto_save_amount', 'auto_save_from_salary_percentage'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def portfolio_user(self, obj):
        if obj.portfolio and obj.portfolio.user:
            url = reverse('admin:Core_user_change', args=[obj.portfolio.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.portfolio.user.get_full_name())
        return '-'
    portfolio_user.short_description = _('کاربر')
    
    def target_amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.target_amount)
    target_amount_display.short_description = _('هدف')
    target_amount_display.admin_order_field = 'target_amount'
    
    def current_amount_display(self, obj):
        return format_html('{:,.0f}', obj.current_amount)
    current_amount_display.short_description = _('فعلی')
    current_amount_display.admin_order_field = 'current_amount'
    
    def progress_display(self, obj):
        percentage = obj.progress_percentage
        color = 'green' if percentage >= 100 else 'blue' if percentage >= 50 else 'orange'
        return format_html('<span style="color: {}; font-weight: bold;">{:.1f}%</span>', color, percentage)
    progress_display.short_description = _('پیشرفت')
    
    def status_badge(self, obj):
        colors = {
            'active': 'green',
            'paused': 'orange',
            'completed': 'blue',
            'cancelled': 'red'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')
