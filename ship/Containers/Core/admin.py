"""
Core Container - Admin Configuration
Enhanced UI/UX for better user experience
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from .models import Tenant, User, Role, Permission, AuditLog


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'tenant_type', 'status', 'feature_flags', 'employee_count', 'created_at']
    list_filter = ['status', 'tenant_type', 'ewa_enabled', 'wealth_enabled', 'banking_enabled', 'credit_enabled', 'created_at']
    search_fields = ['name', 'name_en', 'slug', 'national_id', 'email', 'phone']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات اصلی'), {
            'fields': ('name', 'name_en', 'slug', 'logo', 'tenant_type', 'status')
        }),
        (_('اطلاعات تماس'), {
            'fields': ('email', 'phone', 'address', 'national_id')
        }),
        (_('محدودیت‌ها'), {
            'fields': ('max_employees', 'max_admins'),
            'classes': ('collapse',)
        }),
        (_('قابلیت‌ها'), {
            'fields': ('ewa_enabled', 'wealth_enabled', 'banking_enabled', 'credit_enabled'),
            'description': _('فعال یا غیرفعال کردن سرویس‌های مختلف برای این سازمان')
        }),
        (_('تنظیمات مالی'), {
            'fields': ('ewa_limit_percentage', 'total_ewa_budget', 'total_credit_limit'),
            'classes': ('collapse',)
        }),
        (_('قرارداد'), {
            'fields': ('contract_start', 'contract_end'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def feature_flags(self, obj):
        flags = []
        if obj.ewa_enabled:
            flags.append('<span style="color: green;">EWA</span>')
        if obj.wealth_enabled:
            flags.append('<span style="color: blue;">Wealth</span>')
        if obj.banking_enabled:
            flags.append('<span style="color: purple;">Banking</span>')
        if obj.credit_enabled:
            flags.append('<span style="color: orange;">Credit</span>')
        return format_html(' '.join(flags) if flags else '<span style="color: gray;">-</span>')
    feature_flags.short_description = _('قابلیت‌ها')
    
    def employee_count(self, obj):
        count = obj.users.count()
        return format_html('<strong>{}</strong> / {}', count, obj.max_employees)
    employee_count.short_description = _('کارمندان')


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['phone_number', 'full_name', 'tenant', 'user_type', 'kyc_status_badge', 'is_active', 'date_joined']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'user_type', 'kyc_status', 'tenant', 'date_joined']
    search_fields = ['phone_number', 'first_name', 'last_name', 'national_code', 'email', 'employee_code']
    ordering = ['-date_joined']
    readonly_fields = ['id', 'last_login', 'date_joined']
    
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        (_('اطلاعات شخصی'), {
            'fields': ('first_name', 'last_name', 'national_code', 'birth_date', 'email', 'avatar')
        }),
        (_('سازمان و نقش'), {
            'fields': ('tenant', 'user_type', 'employee_code', 'department', 'job_title', 'hire_date')
        }),
        (_('احراز هویت'), {
            'fields': ('kyc_status', 'kyc_verified_at', 'has_bank_account')
        }),
        (_('دسترسی‌ها'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        (_('قابلیت‌ها'), {
            'fields': ('ewa_enabled', 'credit_enabled'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'password1', 'password2', 'tenant', 'user_type'),
        }),
    )
    
    def full_name(self, obj):
        return obj.get_full_name()
    full_name.short_description = _('نام کامل')
    full_name.admin_order_field = 'first_name'
    
    def kyc_status_badge(self, obj):
        colors = {
            'pending': 'gray',
            'submitted': 'orange',
            'verified': 'green',
            'rejected': 'red'
        }
        color = colors.get(obj.kyc_status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_kyc_status_display()
        )
    kyc_status_badge.short_description = _('وضعیت KYC')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name_fa', 'name', 'tenant', 'is_system', 'permission_count', 'user_count', 'created_at']
    list_filter = ['is_system', 'tenant', 'created_at']
    search_fields = ['name', 'name_fa', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name_fa']
    
    fieldsets = (
        (_('اطلاعات نقش'), {
            'fields': ('name', 'name_fa', 'description', 'tenant', 'is_system')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def permission_count(self, obj):
        count = obj.role_permissions.count()
        return format_html('<strong>{}</strong>', count)
    permission_count.short_description = _('تعداد مجوزها')
    
    def user_count(self, obj):
        count = obj.role_users.count()
        return format_html('<strong>{}</strong>', count)
    user_count.short_description = _('تعداد کاربران')


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['name_fa', 'codename', 'module', 'role_count', 'created_at']
    list_filter = ['module', 'created_at']
    search_fields = ['name', 'name_fa', 'codename', 'module']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['module', 'codename']
    
    fieldsets = (
        (_('اطلاعات مجوز'), {
            'fields': ('name', 'name_fa', 'codename', 'module')
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def role_count(self, obj):
        count = obj.permission_roles.count()
        return format_html('<strong>{}</strong>', count)
    role_count.short_description = _('تعداد نقش‌ها')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user_link', 'action_badge', 'entity_type', 'entity_id', 'ip_address', 'created_at']
    list_filter = ['action', 'entity_type', 'module', 'created_at']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name', 'entity_type', 'entity_id', 'ip_address']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'user', 'tenant', 'action', 'module', 'entity_type', 'entity_id', 'old_values', 'new_values', 'ip_address', 'user_agent', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (_('اطلاعات لاگ'), {
            'fields': ('user', 'tenant', 'action', 'module', 'entity_type', 'entity_id')
        }),
        (_('تغییرات'), {
            'fields': ('old_values', 'new_values'),
            'description': _('مقادیر قبل و بعد از تغییر')
        }),
        (_('اطلاعات شبکه'), {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        (_('اطلاعات سیستمی'), {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def user_link(self, obj):
        if obj.user:
            url = reverse('admin:Core_user_change', args=[obj.user.pk])
            return format_html('<a href="{}">{}</a>', url, obj.user.get_full_name())
        return '-'
    user_link.short_description = _('کاربر')
    user_link.admin_order_field = 'user'
    
    def action_badge(self, obj):
        colors = {
            'create': 'green',
            'update': 'blue',
            'delete': 'red',
            'login': 'purple',
            'logout': 'gray',
            'view': 'orange',
            'export': 'teal',
            'transaction': 'cyan'
        }
        color = colors.get(obj.action, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color, obj.get_action_display()
        )
    action_badge.short_description = _('عملیات')
