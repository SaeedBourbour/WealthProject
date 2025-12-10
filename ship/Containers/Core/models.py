"""
Core Container Models
Narvest Platform - Porto Architecture
Contains: User, Tenant, Organization, Role, Permission models
"""

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
import uuid


class BaseModel(models.Model):
    """
    Abstract base model for all Narvest models
    Provides common fields and soft delete functionality
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(_('تاریخ ایجاد'), auto_now_add=True)
    updated_at = models.DateTimeField(_('تاریخ بروزرسانی'), auto_now=True)
    is_deleted = models.BooleanField(_('حذف شده'), default=False)
    deleted_at = models.DateTimeField(_('تاریخ حذف'), null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save()


class Tenant(BaseModel):
    """
    Multi-tenant Organization Model
    Each tenant represents a company/organization using the platform
    """
    class TenantType(models.TextChoices):
        ENTERPRISE = 'enterprise', _('سازمان بزرگ')
        SME = 'sme', _('کسب و کار متوسط')
        STARTUP = 'startup', _('استارتاپ')
    
    class TenantStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        SUSPENDED = 'suspended', _('معلق')
        TRIAL = 'trial', _('آزمایشی')
        INACTIVE = 'inactive', _('غیرفعال')

    name = models.CharField(_('نام سازمان'), max_length=255)
    name_en = models.CharField(_('نام انگلیسی'), max_length=255, blank=True)
    slug = models.SlugField(_('شناسه یکتا'), unique=True, max_length=100)
    logo = models.ImageField(_('لوگو'), upload_to='tenants/logos/', null=True, blank=True)
    
    tenant_type = models.CharField(
        _('نوع سازمان'),
        max_length=20,
        choices=TenantType.choices,
        default=TenantType.SME
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=TenantStatus.choices,
        default=TenantStatus.TRIAL
    )
    
    # Contact Information
    email = models.EmailField(_('ایمیل'), blank=True)
    phone = models.CharField(_('تلفن'), max_length=20, blank=True)
    address = models.TextField(_('آدرس'), blank=True)
    national_id = models.CharField(_('شناسه ملی'), max_length=20, blank=True, unique=True)
    
    # Configuration
    max_employees = models.PositiveIntegerField(_('حداکثر تعداد کارمند'), default=100)
    max_admins = models.PositiveIntegerField(_('حداکثر تعداد ادمین'), default=2)
    
    # Feature Flags
    ewa_enabled = models.BooleanField(_('سرویس EWA فعال'), default=True)
    wealth_enabled = models.BooleanField(_('سرویس مدیریت ثروت فعال'), default=True)
    banking_enabled = models.BooleanField(_('سرویس بانکی فعال'), default=True)
    credit_enabled = models.BooleanField(_('سرویس اعتبار فعال'), default=True)
    
    # Financial Settings
    ewa_limit_percentage = models.DecimalField(
        _('سقف EWA (درصد)'),
        max_digits=5, decimal_places=2,
        default=50.00
    )
    total_ewa_budget = models.DecimalField(
        _('بودجه کل EWA'),
        max_digits=20, decimal_places=0,
        default=0
    )
    total_credit_limit = models.DecimalField(
        _('سقف کل اعتبار'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Contract Dates
    contract_start = models.DateField(_('شروع قرارداد'), null=True, blank=True)
    contract_end = models.DateField(_('پایان قرارداد'), null=True, blank=True)

    class Meta:
        verbose_name = _('سازمان')
        verbose_name_plural = _('سازمان‌ها')
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    """Custom user manager for Narvest User model"""
    
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError(_('شماره موبایل الزامی است'))
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractUser, BaseModel):
    """
    Custom User Model for Narvest Platform
    Extends Django's AbstractUser with additional fields for wealth management
    """
    class UserType(models.TextChoices):
        PLATFORM_ADMIN = 'platform_admin', _('ادمین پلتفرم')
        COMPANY_ADMIN = 'company_admin', _('ادمین شرکت')
        HR_MANAGER = 'hr_manager', _('مدیر منابع انسانی')
        EMPLOYEE = 'employee', _('کارمند')
        SENIOR_EMPLOYEE = 'senior_employee', _('کارمند ارشد')
        MANAGER = 'manager', _('مدیر')
        SENIOR_MANAGER = 'senior_manager', _('مدیر ارشد')
        MERCHANT = 'merchant', _('پذیرنده')
    
    class KYCStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        SUBMITTED = 'submitted', _('ارسال شده')
        VERIFIED = 'verified', _('تایید شده')
        REJECTED = 'rejected', _('رد شده')

    # Override username to use phone number
    username = None
    phone_number = models.CharField(
        _('شماره موبایل'),
        max_length=15,
        unique=True
    )
    
    # Personal Information
    national_code = models.CharField(_('کد ملی'), max_length=10, blank=True, unique=True, null=True)
    birth_date = models.DateField(_('تاریخ تولد'), null=True, blank=True)
    avatar = models.ImageField(_('تصویر پروفایل'), upload_to='users/avatars/', null=True, blank=True)
    
    # Employment Information
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='users',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    user_type = models.CharField(
        _('نوع کاربر'),
        max_length=20,
        choices=UserType.choices,
        default=UserType.EMPLOYEE
    )
    employee_code = models.CharField(_('کد پرسنلی'), max_length=50, blank=True)
    department = models.CharField(_('واحد سازمانی'), max_length=100, blank=True)
    job_title = models.CharField(_('عنوان شغلی'), max_length=100, blank=True)
    hire_date = models.DateField(_('تاریخ استخدام'), null=True, blank=True)
    
    # KYC & Banking
    kyc_status = models.CharField(
        _('وضعیت احراز هویت'),
        max_length=20,
        choices=KYCStatus.choices,
        default=KYCStatus.PENDING
    )
    kyc_verified_at = models.DateTimeField(_('تاریخ تایید KYC'), null=True, blank=True)
    has_bank_account = models.BooleanField(_('حساب بانکی دارد'), default=False)
    
    # Feature Access
    ewa_enabled = models.BooleanField(_('دسترسی EWA'), default=True)
    credit_enabled = models.BooleanField(_('دسترسی اعتبار'), default=True)

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    objects = UserManager()

    class Meta:
        verbose_name = _('کاربر')
        verbose_name_plural = _('کاربران')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name()} ({self.phone_number})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.phone_number


class Role(BaseModel):
    """Role model for RBAC"""
    name = models.CharField(_('نام نقش'), max_length=100)
    name_fa = models.CharField(_('نام فارسی'), max_length=100)
    description = models.TextField(_('توضیحات'), blank=True)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='roles',
        null=True, blank=True
    )
    is_system = models.BooleanField(_('نقش سیستمی'), default=False)
    
    class Meta:
        verbose_name = _('نقش')
        verbose_name_plural = _('نقش‌ها')
        unique_together = ['name', 'tenant']

    def __str__(self):
        return self.name_fa


class Permission(BaseModel):
    """Permission model for fine-grained access control"""
    name = models.CharField(_('نام مجوز'), max_length=100, unique=True)
    name_fa = models.CharField(_('نام فارسی'), max_length=100)
    codename = models.CharField(_('کد مجوز'), max_length=100, unique=True)
    module = models.CharField(_('ماژول'), max_length=50)
    
    class Meta:
        verbose_name = _('مجوز')
        verbose_name_plural = _('مجوزها')

    def __str__(self):
        return f"{self.module}.{self.codename}"


class UserRole(BaseModel):
    """Many-to-many relationship between User and Role"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_users')
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='assigned_roles'
    )
    
    class Meta:
        verbose_name = _('نقش کاربر')
        verbose_name_plural = _('نقش‌های کاربران')
        unique_together = ['user', 'role']


class RolePermission(BaseModel):
    """Many-to-many relationship between Role and Permission"""
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='permission_roles')
    
    class Meta:
        verbose_name = _('مجوز نقش')
        verbose_name_plural = _('مجوزهای نقش‌ها')
        unique_together = ['role', 'permission']


class AuditLog(BaseModel):
    """Audit log for tracking all user actions"""
    class ActionType(models.TextChoices):
        CREATE = 'create', _('ایجاد')
        UPDATE = 'update', _('بروزرسانی')
        DELETE = 'delete', _('حذف')
        LOGIN = 'login', _('ورود')
        LOGOUT = 'logout', _('خروج')
        VIEW = 'view', _('مشاهده')
        EXPORT = 'export', _('خروجی')
        TRANSACTION = 'transaction', _('تراکنش')

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    tenant = models.ForeignKey(Tenant, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(_('عملیات'), max_length=20, choices=ActionType.choices)
    module = models.CharField(_('ماژول'), max_length=50)
    entity_type = models.CharField(_('نوع موجودیت'), max_length=100)
    entity_id = models.CharField(_('شناسه موجودیت'), max_length=100)
    old_values = models.JSONField(_('مقادیر قبلی'), null=True, blank=True)
    new_values = models.JSONField(_('مقادیر جدید'), null=True, blank=True)
    ip_address = models.GenericIPAddressField(_('آدرس IP'), null=True, blank=True)
    user_agent = models.TextField(_('User Agent'), blank=True)

    class Meta:
        verbose_name = _('لاگ فعالیت')
        verbose_name_plural = _('لاگ‌های فعالیت')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['tenant', 'created_at']),
            models.Index(fields=['entity_type', 'entity_id']),
        ]

    def __str__(self):
        return f"{self.user} - {self.action} - {self.entity_type}"
