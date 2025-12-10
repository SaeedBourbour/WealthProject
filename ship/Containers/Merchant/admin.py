"""
Merchant Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from decimal import Decimal
from .models import (
    MerchantCategory, Merchant, MerchantGroup,
    MerchantTransaction, Settlement, Dispute
)


class MerchantTransactionInline(admin.TabularInline):
    """Inline for MerchantTransaction in Merchant admin"""
    model = MerchantTransaction
    extra = 0
    fields = ['user', 'net_amount', 'status', 'created_at']
    readonly_fields = ['created_at']


class DisputeInline(admin.TabularInline):
    """Inline for Dispute in MerchantTransaction admin"""
    model = Dispute
    extra = 0
    fields = ['reason', 'status', 'refund_amount', 'created_at']
    readonly_fields = ['created_at']


@admin.register(MerchantCategory)
class MerchantCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'cashback_percentage_display', 'is_restricted_badge', 'is_active_badge', 'created_at']
    list_filter = ['is_restricted', 'is_active', 'credit_allowed', 'created_at']
    search_fields = ['name', 'name_en', 'code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات دسته‌بندی'), {
            'fields': ('code', 'name', 'name_en', 'description', 'icon')
        }),
        (_('تنظیمات ریسک'), {
            'fields': ('is_restricted', 'daily_limit', 'credit_allowed')
        }),
        (_('کش‌بک'), {
            'fields': ('cashback_percentage',)
        }),
        (_('وضعیت'), {
            'fields': ('is_active',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def cashback_percentage_display(self, obj):
        if obj.cashback_percentage > 0:
            return format_html('<strong style="color: green;">{:.2f}%</strong>', obj.cashback_percentage)
        return '-'
    cashback_percentage_display.short_description = _('کش‌بک')
    
    def is_restricted_badge(self, obj):
        if obj.is_restricted:
            return format_html('<span style="color: red;">✓</span>')
        return format_html('<span style="color: green;">✗</span>')
    is_restricted_badge.short_description = _('محدود')
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_active_badge.short_description = _('فعال')


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'merchant_id', 'status_badge', 'commission_rate_display', 'settlement_cycle', 'total_volume_display', 'transaction_count', 'created_at']
    list_filter = ['category', 'status', 'settlement_cycle', 'cashback_enabled', 'created_at']
    search_fields = ['name', 'name_en', 'brand_name', 'merchant_id', 'national_id', 'phone', 'email']
    readonly_fields = ['id', 'merchant_id', 'total_transactions', 'total_volume', 'created_at', 'updated_at']
    inlines = [MerchantTransactionInline]
    date_hierarchy = 'created_at'
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات اصلی'), {
            'fields': ('name', 'name_en', 'brand_name', 'logo', 'merchant_id', 'category', 'national_id')
        }),
        (_('اطلاعات تماس'), {
            'fields': ('phone', 'email', 'website', 'address', 'city', 'postal_code')
        }),
        (_('وضعیت'), {
            'fields': ('status', 'admin_user')
        }),
        (_('حساب تسویه'), {
            'fields': ('settlement_iban', 'settlement_bank_name', 'settlement_cycle')
        }),
        (_('کمیسیون و کارمزد'), {
            'fields': ('commission_rate', 'fixed_fee')
        }),
        (_('کش‌بک'), {
            'fields': ('cashback_enabled', 'cashback_percentage'),
            'classes': ('collapse',)
        }),
        (_('محدودیت‌ها'), {
            'fields': ('daily_transaction_limit', 'single_transaction_limit'),
            'classes': ('collapse',)
        }),
        (_('قرارداد'), {
            'fields': ('contract_start', 'contract_end'),
            'classes': ('collapse',)
        }),
        (_('آمار'), {
            'fields': ('total_transactions', 'total_volume'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'active': 'green',
            'suspended': 'red',
            'blacklisted': 'darkred',
            'inactive': 'gray'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')
    
    def commission_rate_display(self, obj):
        return format_html('<strong>{:.2f}%</strong>', obj.commission_rate)
    commission_rate_display.short_description = _('کمیسیون')
    
    def total_volume_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.total_volume)
    total_volume_display.short_description = _('حجم تراکنش‌ها')
    total_volume_display.admin_order_field = 'total_volume'
    
    def transaction_count(self, obj):
        return format_html('<strong>{}</strong>', obj.total_transactions)
    transaction_count.short_description = _('تعداد تراکنش')


@admin.register(MerchantGroup)
class MerchantGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'tenant', 'merchant_count', 'is_active_badge', 'created_at']
    list_filter = ['is_active', 'tenant', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    filter_horizontal = ['merchants']
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات گروه'), {
            'fields': ('name', 'tenant', 'description', 'is_active')
        }),
        (_('پذیرندگان'), {
            'fields': ('merchants',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def merchant_count(self, obj):
        count = obj.merchants.count()
        return format_html('<strong>{}</strong>', count)
    merchant_count.short_description = _('تعداد پذیرندگان')
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_active_badge.short_description = _('فعال')


@admin.register(MerchantTransaction)
class MerchantTransactionAdmin(admin.ModelAdmin):
    list_display = ['merchant_link', 'user_link', 'net_amount_display', 'payment_method', 'status_badge', 'reference_number', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['merchant__name', 'user__phone_number', 'user__first_name', 'user__last_name', 'reference_number', 'receipt_number']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'reference_number', 'commission_amount', 'cashback_amount', 'settlement_amount', 'settled_at', 'refunded_at', 'created_at', 'updated_at']
    inlines = [DisputeInline]
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات تراکنش'), {
            'fields': ('merchant', 'user', 'reference_number', 'terminal_id', 'payment_method', 'status')
        }),
        (_('مبالغ'), {
            'fields': ('gross_amount', 'discount_amount', 'net_amount')
        }),
        (_('کمیسیون و کارمزد'), {
            'fields': ('commission_amount', 'fixed_fee_amount', 'settlement_amount')
        }),
        (_('کش‌بک'), {
            'fields': ('cashback_amount',),
            'classes': ('collapse',)
        }),
        (_('جزئیات پرداخت'), {
            'fields': ('wallet_amount', 'credit_amount', 'card_amount'),
            'classes': ('collapse',)
        }),
        (_('تسویه'), {
            'fields': ('settled_at', 'settlement_reference'),
            'classes': ('collapse',)
        }),
        (_('برگشت'), {
            'fields': ('refunded_amount', 'refunded_at'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات اضافی'), {
            'fields': ('description', 'receipt_number'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def merchant_link(self, obj):
        if obj.merchant:
            url = reverse('admin:Merchant_merchant_change', args=[obj.merchant.pk])
            return format_html('<a href="{}">{}</a>', url, obj.merchant.name)
        return '-'
    merchant_link.short_description = _('پذیرنده')
    
    def user_link(self, obj):
        if obj.user:
            url = reverse('admin:Core_user_change', args=[obj.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.user.get_full_name())
        return '-'
    user_link.short_description = _('کاربر')
    
    def net_amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.net_amount)
    net_amount_display.short_description = _('مبلغ خالص')
    net_amount_display.admin_order_field = 'net_amount'
    
    def status_badge(self, obj):
        colors = {
            'pending': 'gray',
            'authorized': 'blue',
            'captured': 'green',
            'settled': 'darkgreen',
            'refunded': 'orange',
            'partially_refunded': 'yellow',
            'cancelled': 'red',
            'failed': 'darkred',
            'disputed': 'purple'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ['merchant_link', 'period_display', 'transaction_count', 'gross_amount_display', 'commission_display', 'net_amount_display', 'status_badge', 'settlement_date']
    list_filter = ['status', 'settlement_date', 'created_at']
    search_fields = ['merchant__name', 'merchant__merchant_id', 'payment_reference']
    date_hierarchy = 'settlement_date'
    readonly_fields = ['id', 'total_transactions', 'gross_amount', 'total_commission', 'total_fees', 'total_refunds', 'net_amount', 'paid_at', 'created_at', 'updated_at']
    ordering = ['-settlement_date']
    
    fieldsets = (
        (_('اطلاعات تسویه'), {
            'fields': ('merchant', 'settlement_date', 'period_start', 'period_end', 'status')
        }),
        (_('آمار تراکنش‌ها'), {
            'fields': ('total_transactions',)
        }),
        (_('مبالغ'), {
            'fields': ('gross_amount', 'total_commission', 'total_fees', 'total_refunds', 'net_amount')
        }),
        (_('پرداخت'), {
            'fields': ('payment_reference', 'paid_at', 'report_file'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def merchant_link(self, obj):
        if obj.merchant:
            url = reverse('admin:Merchant_merchant_change', args=[obj.merchant.pk])
            return format_html('<a href="{}">{}</a>', url, obj.merchant.name)
        return '-'
    merchant_link.short_description = _('پذیرنده')
    
    def period_display(self, obj):
        return format_html('{} تا {}', obj.period_start, obj.period_end)
    period_display.short_description = _('دوره')
    
    def transaction_count(self, obj):
        return format_html('<strong>{}</strong>', obj.total_transactions)
    transaction_count.short_description = _('تعداد')
    
    def gross_amount_display(self, obj):
        return format_html('{:,.0f}', obj.gross_amount)
    gross_amount_display.short_description = _('ناخالص')
    
    def commission_display(self, obj):
        return format_html('<span style="color: red;">{:,.0f}</span>', obj.total_commission)
    commission_display.short_description = _('کمیسیون')
    
    def net_amount_display(self, obj):
        return format_html('<strong style="color: green;">{:,.0f}</strong>', obj.net_amount)
    net_amount_display.short_description = _('خالص')
    net_amount_display.admin_order_field = 'net_amount'
    
    def status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'processing': 'blue',
            'completed': 'green',
            'failed': 'red'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')


@admin.register(Dispute)
class DisputeAdmin(admin.ModelAdmin):
    list_display = ['transaction_link', 'status_badge', 'refund_amount_display', 'resolved_by', 'resolved_at', 'created_at']
    list_filter = ['status', 'created_at', 'resolved_at']
    search_fields = ['transaction__reference_number', 'transaction__merchant__name', 'transaction__user__phone_number', 'reason']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'resolved_at', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات اختلاف'), {
            'fields': ('transaction', 'reason', 'status')
        }),
        (_('حل اختلاف'), {
            'fields': ('resolution', 'resolved_by', 'resolved_at', 'refund_amount')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def transaction_link(self, obj):
        if obj.transaction:
            url = reverse('admin:Merchant_merchanttransaction_change', args=[obj.transaction.pk])
            return format_html('<a href="{}">{}</a>', url, obj.transaction.reference_number)
        return '-'
    transaction_link.short_description = _('تراکنش')
    
    def refund_amount_display(self, obj):
        if obj.refund_amount > 0:
            return format_html('<strong style="color: red;">{:,.0f}</strong>', obj.refund_amount)
        return '-'
    refund_amount_display.short_description = _('مبلغ برگشتی')
    
    def status_badge(self, obj):
        colors = {
            'open': 'orange',
            'investigating': 'blue',
            'resolved_merchant': 'green',
            'resolved_customer': 'red',
            'closed': 'gray'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')
