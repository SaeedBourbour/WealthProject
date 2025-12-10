"""
Platform Container - Models
سیستم مدیریت پلتفرم و تنظیمات
"""
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from ship.Containers.Core.models import BaseModel


class SystemConfig(BaseModel):
    """
    تنظیمات سیستم
    """
    key = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_('کلید'),
    )
    value = models.TextField(
        verbose_name=_('مقدار'),
    )
    value_type = models.CharField(
        max_length=20,
        choices=[
            ('string', 'متن'),
            ('integer', 'عدد صحیح'),
            ('decimal', 'عدد اعشاری'),
            ('boolean', 'بولین'),
            ('json', 'JSON'),
        ],
        default='string',
        verbose_name=_('نوع مقدار'),
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('توضیحات'),
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name=_('عمومی'),
        help_text=_('آیا از طریق API قابل دسترسی است؟'),
    )
    
    class Meta:
        db_table = 'platform_system_config'
        verbose_name = _('تنظیم سیستم')
        verbose_name_plural = _('تنظیمات سیستم')
    
    def __str__(self):
        return self.key


class FeatureFlag(BaseModel):
    """
    پرچم‌های قابلیت
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_('نام'),
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('توضیحات'),
    )
    is_enabled = models.BooleanField(
        default=False,
        verbose_name=_('فعال'),
    )
    tenant_specific = models.BooleanField(
        default=False,
        verbose_name=_('مختص سازمان'),
        help_text=_('آیا برای هر سازمان جداگانه تنظیم می‌شود؟'),
    )
    rollout_percentage = models.PositiveIntegerField(
        default=100,
        verbose_name=_('درصد انتشار'),
        help_text=_('درصد کاربرانی که این قابلیت را می‌بینند'),
    )
    
    class Meta:
        db_table = 'platform_feature_flags'
        verbose_name = _('پرچم قابلیت')
        verbose_name_plural = _('پرچم‌های قابلیت')
    
    def __str__(self):
        return self.name


class TenantFeatureFlag(BaseModel):
    """
    پرچم قابلیت مختص سازمان
    """
    tenant = models.ForeignKey(
        'Core.Tenant',
        on_delete=models.CASCADE,
        related_name='feature_flags',
        verbose_name=_('سازمان'),
    )
    feature = models.ForeignKey(
        FeatureFlag,
        on_delete=models.CASCADE,
        related_name='tenant_overrides',
        verbose_name=_('قابلیت'),
    )
    is_enabled = models.BooleanField(
        default=True,
        verbose_name=_('فعال'),
    )
    
    class Meta:
        db_table = 'platform_tenant_feature_flags'
        verbose_name = _('قابلیت سازمان')
        verbose_name_plural = _('قابلیت‌های سازمان')
        unique_together = ['tenant', 'feature']
    
    def __str__(self):
        return f"{self.tenant} - {self.feature}"


class Notification(BaseModel):
    """
    اعلان‌ها
    """
    class NotificationType(models.TextChoices):
        INFO = 'info', _('اطلاعات')
        SUCCESS = 'success', _('موفقیت')
        WARNING = 'warning', _('هشدار')
        ERROR = 'error', _('خطا')
    
    class NotificationChannel(models.TextChoices):
        IN_APP = 'in_app', _('درون برنامه')
        SMS = 'sms', _('پیامک')
        EMAIL = 'email', _('ایمیل')
        PUSH = 'push', _('پوش')
    
    user = models.ForeignKey(
        'Core.User',
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('کاربر'),
    )
    title = models.CharField(
        max_length=200,
        verbose_name=_('عنوان'),
    )
    message = models.TextField(
        verbose_name=_('پیام'),
    )
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
        default=NotificationType.INFO,
        verbose_name=_('نوع'),
    )
    channel = models.CharField(
        max_length=20,
        choices=NotificationChannel.choices,
        default=NotificationChannel.IN_APP,
        verbose_name=_('کانال'),
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('خوانده شده'),
    )
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('زمان خوانده شدن'),
    )
    action_url = models.URLField(
        blank=True,
        verbose_name=_('لینک عملیات'),
    )
    
    class Meta:
        db_table = 'platform_notifications'
        verbose_name = _('اعلان')
        verbose_name_plural = _('اعلان‌ها')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user} - {self.title}"


class SupportTicket(BaseModel):
    """
    تیکت پشتیبانی
    """
    class TicketStatus(models.TextChoices):
        OPEN = 'open', _('باز')
        IN_PROGRESS = 'in_progress', _('در حال بررسی')
        WAITING_USER = 'waiting_user', _('منتظر کاربر')
        RESOLVED = 'resolved', _('حل شده')
        CLOSED = 'closed', _('بسته')
    
    class TicketPriority(models.TextChoices):
        LOW = 'low', _('کم')
        MEDIUM = 'medium', _('متوسط')
        HIGH = 'high', _('زیاد')
        URGENT = 'urgent', _('فوری')
    
    ticket_number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name=_('شماره تیکت'),
    )
    user = models.ForeignKey(
        'Core.User',
        on_delete=models.CASCADE,
        related_name='support_tickets',
        verbose_name=_('کاربر'),
    )
    subject = models.CharField(
        max_length=200,
        verbose_name=_('موضوع'),
    )
    description = models.TextField(
        verbose_name=_('توضیحات'),
    )
    status = models.CharField(
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.OPEN,
        verbose_name=_('وضعیت'),
    )
    priority = models.CharField(
        max_length=20,
        choices=TicketPriority.choices,
        default=TicketPriority.MEDIUM,
        verbose_name=_('اولویت'),
    )
    assigned_to = models.ForeignKey(
        'Core.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets',
        verbose_name=_('ارجاع به'),
    )
    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('زمان حل'),
    )
    
    class Meta:
        db_table = 'platform_support_tickets'
        verbose_name = _('تیکت پشتیبانی')
        verbose_name_plural = _('تیکت‌های پشتیبانی')
    
    def __str__(self):
        return f"{self.ticket_number} - {self.subject}"
    
    def save(self, *args, **kwargs):
        if not self.ticket_number:
            import random
            self.ticket_number = f"TKT-{random.randint(100000, 999999)}"
        super().save(*args, **kwargs)


class TicketMessage(BaseModel):
    """
    پیام‌های تیکت
    """
    ticket = models.ForeignKey(
        SupportTicket,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('تیکت'),
    )
    sender = models.ForeignKey(
        'Core.User',
        on_delete=models.CASCADE,
        verbose_name=_('فرستنده'),
    )
    message = models.TextField(
        verbose_name=_('پیام'),
    )
    is_internal = models.BooleanField(
        default=False,
        verbose_name=_('داخلی'),
        help_text=_('یادداشت داخلی - کاربر نمی‌بیند'),
    )
    
    class Meta:
        db_table = 'platform_ticket_messages'
        verbose_name = _('پیام تیکت')
        verbose_name_plural = _('پیام‌های تیکت')
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.ticket.ticket_number} - {self.sender}"
