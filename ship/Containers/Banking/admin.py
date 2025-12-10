"""
Banking Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from decimal import Decimal
from .models import (
    Bank, BankAccount, Wallet, Card,
    WalletTransaction, BankTransfer
)


class BankAccountInline(admin.TabularInline):
    """Inline for BankAccount in User admin"""
    model = BankAccount
    extra = 0
    fields = ['bank', 'account_number', 'iban', 'account_type', 'is_default', 'is_verified', 'status']
    readonly_fields = ['iban']


@admin.register(Bank)
class BankAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'swift_code', 'is_active', 'supports_instant_transfer', 'created_at']
    list_filter = ['is_active', 'supports_instant_transfer', 'created_at']
    search_fields = ['name', 'name_en', 'code', 'swift_code']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات اصلی'), {
            'fields': ('name', 'name_en', 'code', 'swift_code', 'logo', 'is_active')
        }),
        (_('تنظیمات API'), {
            'fields': ('api_endpoint', 'supports_instant_transfer'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'bank', 'account_number_display', 'iban_display', 'account_type', 'is_default', 'is_verified', 'status', 'created_at']
    list_filter = ['bank', 'account_type', 'status', 'is_verified', 'is_default', 'is_salary_account', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name', 'account_number', 'iban']
    readonly_fields = ['id', 'iban', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات حساب'), {
            'fields': ('user', 'bank', 'account_number', 'iban', 'account_type', 'status')
        }),
        (_('تنظیمات'), {
            'fields': ('is_default', 'is_verified', 'is_salary_account', 'verified_at')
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
    
    def account_number_display(self, obj):
        if obj.account_number:
            return f"****{obj.account_number[-4:]}"
        return '-'
    account_number_display.short_description = _('شماره حساب')
    
    def iban_display(self, obj):
        if obj.iban:
            return f"{obj.iban[:4]} **** **** {obj.iban[-4:]}"
        return '-'
    iban_display.short_description = _('شبا')


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'wallet_type', 'balance_display', 'blocked_balance_display', 'available_balance_display', 'status', 'created_at']
    list_filter = ['wallet_type', 'status', 'credit_enabled', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'balance', 'blocked_balance', 'available_balance', 'total_deposited', 'total_withdrawn', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات کیف پول'), {
            'fields': ('user', 'tenant', 'wallet_type', 'status')
        }),
        (_('موجودی'), {
            'fields': ('balance', 'blocked_balance', 'available_balance', 'total_deposited', 'total_withdrawn')
        }),
        (_('اعتبار'), {
            'fields': ('credit_enabled', 'credit_limit', 'credit_used', 'available_credit'),
            'classes': ('collapse',)
        }),
        (_('محدودیت‌ها'), {
            'fields': ('daily_transfer_limit', 'daily_purchase_limit'),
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
    
    def balance_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.balance)
    balance_display.short_description = _('موجودی')
    balance_display.admin_order_field = 'balance'
    
    def blocked_balance_display(self, obj):
        return format_html('{:,.0f}', obj.blocked_balance)
    blocked_balance_display.short_description = _('مسدود شده')
    blocked_balance_display.admin_order_field = 'blocked_balance'
    
    def available_balance_display(self, obj):
        return format_html('<strong style="color: green;">{:,.0f}</strong>', obj.available_balance)
    available_balance_display.short_description = _('موجودی قابل استفاده')
    
    def available_credit(self, obj):
        return obj.credit_limit - obj.credit_used
    available_credit.short_description = _('اعتبار قابل استفاده')


class CardInline(admin.TabularInline):
    """Inline for Card in Wallet admin"""
    model = Card
    extra = 0
    fields = ['card_type', 'masked_card_number', 'status', 'expiry_date', 'is_physical']
    readonly_fields = ['masked_card_number']


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'card_type', 'masked_card_number', 'status', 'expiry_date', 'is_physical', 'daily_used_display', 'created_at']
    list_filter = ['card_type', 'status', 'is_physical', 'pin_set', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name', 'card_number']
    readonly_fields = ['id', 'card_number', 'cvv2_hash', 'masked_number', 'daily_used', 'monthly_used', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات کارت'), {
            'fields': ('user', 'wallet', 'card_type', 'card_number', 'masked_number', 'status', 'expiry_date')
        }),
        (_('امنیت'), {
            'fields': ('cvv2_hash', 'pin_set', 'pin_attempts', 'pin_blocked_until'),
            'classes': ('collapse',)
        }),
        (_('محدودیت‌ها'), {
            'fields': ('daily_limit', 'monthly_limit', 'per_transaction_limit', 'daily_used', 'monthly_used')
        }),
        (_('اطلاعات فیزیکی'), {
            'fields': ('is_physical', 'delivery_address', 'delivered_at', 'activated_at'),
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
    
    def masked_card_number(self, obj):
        if obj.card_number:
            return format_html('<code>{}</code>', obj.masked_number)
        return "-"
    masked_card_number.short_description = _('شماره کارت')
    
    def daily_used_display(self, obj):
        return format_html('{:,.0f} / {:,.0f}', obj.daily_used, obj.daily_limit)
    daily_used_display.short_description = _('مصرف روزانه')


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'transaction_type', 'amount_display', 'fee_display', 'status', 'reference_number', 'created_at']
    list_filter = ['transaction_type', 'status', 'created_at']
    search_fields = ['wallet__user__phone_number', 'wallet__user__first_name', 'wallet__user__last_name', 'reference_number', 'external_reference', 'merchant_name']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'reference_number', 'external_reference', 'balance_before', 'balance_after', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات تراکنش'), {
            'fields': ('wallet', 'transaction_type', 'status', 'reference_number', 'external_reference')
        }),
        (_('مبالغ'), {
            'fields': ('amount', 'fee', 'balance_before', 'balance_after')
        }),
        (_('اطلاعات مرتبط'), {
            'fields': ('related_transaction', 'merchant_name', 'merchant_id', 'description'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_link(self, obj):
        if obj.wallet and obj.wallet.user:
            url = reverse('admin:Core_user_change', args=[obj.wallet.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.wallet.user.get_full_name())
        return '-'
    user_link.short_description = _('کاربر')
    
    def amount_display(self, obj):
        color = 'green' if obj.transaction_type in ['deposit', 'transfer_in', 'refund', 'salary', 'welfare', 'cashback'] else 'red'
        return format_html('<strong style="color: {};">{:,.0f}</strong>', color, obj.amount)
    amount_display.short_description = _('مبلغ')
    amount_display.admin_order_field = 'amount'
    
    def fee_display(self, obj):
        if obj.fee > 0:
            return format_html('<span style="color: orange;">{:,.0f}</span>', obj.fee)
        return '-'
    fee_display.short_description = _('کارمزد')


@admin.register(BankTransfer)
class BankTransferAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'transfer_type', 'amount_display', 'fee_display', 'status', 'reference_number', 'destination_name', 'created_at']
    list_filter = ['transfer_type', 'status', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name', 'reference_number', 'tracking_id', 'destination_iban', 'destination_name']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'reference_number', 'tracking_id', 'processed_at', 'completed_at', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات انتقال'), {
            'fields': ('user', 'transfer_type', 'status', 'reference_number', 'tracking_id')
        }),
        (_('مبدا'), {
            'fields': ('source_wallet', 'source_account')
        }),
        (_('مقصد'), {
            'fields': ('destination_iban', 'destination_name', 'destination_bank_code')
        }),
        (_('مبالغ'), {
            'fields': ('amount', 'fee', 'description')
        }),
        (_('زمان‌بندی'), {
            'fields': ('processed_at', 'completed_at'),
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
    
    def amount_display(self, obj):
        return format_html('<strong>{:,.0f}</strong>', obj.amount)
    amount_display.short_description = _('مبلغ')
    amount_display.admin_order_field = 'amount'
    
    def fee_display(self, obj):
        if obj.fee > 0:
            return format_html('<span style="color: orange;">{:,.0f}</span>', obj.fee)
        return '-'
    fee_display.short_description = _('کارمزد')
