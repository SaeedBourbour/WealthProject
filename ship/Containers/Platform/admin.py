"""
Platform Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from .models import (
    SystemConfig, FeatureFlag, TenantFeatureFlag,
    Notification, SupportTicket, TicketMessage
)


class TicketMessageInline(admin.TabularInline):
    """Inline for TicketMessage in SupportTicket admin"""
    model = TicketMessage
    extra = 0
    fields = ['sender', 'message', 'is_internal', 'created_at']
    readonly_fields = ['created_at']


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    list_display = ['key', 'value_type', 'value_preview', 'is_public_badge', 'created_at']
    list_filter = ['value_type', 'is_public', 'created_at']
    search_fields = ['key', 'description', 'value']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['key']
    
    fieldsets = (
        (_('اطلاعات تنظیمات'), {
            'fields': ('key', 'value', 'value_type', 'description', 'is_public')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def value_preview(self, obj):
        if len(str(obj.value)) > 50:
            return format_html('<code>{}</code>', str(obj.value)[:50] + '...')
        return format_html('<code>{}</code>', obj.value)
    value_preview.short_description = _('مقدار')
    
    def is_public_badge(self, obj):
        if obj.is_public:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_public_badge.short_description = _('عمومی')


@admin.register(FeatureFlag)
class FeatureFlagAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_enabled_badge', 'tenant_specific_badge', 'rollout_percentage_display', 'created_at']
    list_filter = ['is_enabled', 'tenant_specific', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']
    
    fieldsets = (
        (_('اطلاعات Feature Flag'), {
            'fields': ('name', 'description', 'is_enabled', 'tenant_specific', 'rollout_percentage')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_enabled_badge(self, obj):
        if obj.is_enabled:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_enabled_badge.short_description = _('فعال')
    
    def tenant_specific_badge(self, obj):
        if obj.tenant_specific:
            return format_html('<span style="color: blue;">✓</span>')
        return format_html('<span style="color: gray;">✗</span>')
    tenant_specific_badge.short_description = _('مخصوص Tenant')
    
    def rollout_percentage_display(self, obj):
        return format_html('<strong>{}%</strong>', obj.rollout_percentage)
    rollout_percentage_display.short_description = _('درصد Rollout')


@admin.register(TenantFeatureFlag)
class TenantFeatureFlagAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'feature', 'is_enabled_badge', 'created_at']
    list_filter = ['is_enabled', 'tenant', 'feature', 'created_at']
    search_fields = ['tenant__name', 'feature__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات Feature Flag Tenant'), {
            'fields': ('tenant', 'feature', 'is_enabled')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_enabled_badge(self, obj):
        if obj.is_enabled:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_enabled_badge.short_description = _('فعال')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'title', 'notification_type', 'channel', 'is_read_badge', 'created_at']
    list_filter = ['notification_type', 'channel', 'is_read', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name', 'title', 'message']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات اعلان'), {
            'fields': ('user', 'title', 'message', 'notification_type', 'channel')
        }),
        (_('وضعیت'), {
            'fields': ('is_read', 'read_at')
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
    
    def is_read_badge(self, obj):
        if obj.is_read:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: orange;">✗</span>')
    is_read_badge.short_description = _('خوانده شده')


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'user_link', 'subject', 'status_badge', 'priority_badge', 'message_count', 'created_at']
    list_filter = ['status', 'priority', 'created_at']
    search_fields = ['ticket_number', 'user__phone_number', 'user__first_name', 'subject', 'description']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'ticket_number', 'created_at', 'updated_at']
    inlines = [TicketMessageInline]
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات تیکت'), {
            'fields': ('ticket_number', 'user', 'subject', 'description', 'status', 'priority')
        }),
        (_('تخصیص'), {
            'fields': ('assigned_to',),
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
    
    def status_badge(self, obj):
        colors = {
            'open': 'orange',
            'in_progress': 'blue',
            'resolved': 'green',
            'closed': 'gray',
            'cancelled': 'red'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('وضعیت')
    
    def priority_badge(self, obj):
        colors = {
            'low': 'green',
            'medium': 'orange',
            'high': 'red',
            'urgent': 'darkred'
        }
        color = colors.get(obj.priority, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_priority_display()
        )
    priority_badge.short_description = _('اولویت')
    
    def message_count(self, obj):
        count = obj.messages.count()
        return format_html('<strong>{}</strong>', count)
    message_count.short_description = _('پیام‌ها')


@admin.register(TicketMessage)
class TicketMessageAdmin(admin.ModelAdmin):
    list_display = ['ticket_link', 'sender_link', 'message_preview', 'is_internal_badge', 'created_at']
    list_filter = ['is_internal', 'created_at']
    search_fields = ['ticket__ticket_number', 'sender__phone_number', 'message']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات پیام'), {
            'fields': ('ticket', 'sender', 'message', 'is_internal')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def ticket_link(self, obj):
        if obj.ticket:
            url = reverse('admin:Platform_supportticket_change', args=[obj.ticket.pk])
            return format_html('<a href="{}">{}</a>', url, obj.ticket.ticket_number)
        return '-'
    ticket_link.short_description = _('تیکت')
    
    def sender_link(self, obj):
        if obj.sender:
            url = reverse('admin:Core_user_change', args=[obj.sender.pk])
            return format_html('<a href="{}">{}</a>', url, obj.sender.get_full_name())
        return '-'
    sender_link.short_description = _('فرستنده')
    
    def message_preview(self, obj):
        if len(obj.message) > 100:
            return format_html('{}...', obj.message[:100])
        return obj.message
    message_preview.short_description = _('پیام')
    
    def is_internal_badge(self, obj):
        if obj.is_internal:
            return format_html('<span style="color: blue;">✓</span>')
        return format_html('<span style="color: gray;">✗</span>')
    is_internal_badge.short_description = _('داخلی')
