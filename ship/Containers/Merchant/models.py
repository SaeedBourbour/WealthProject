"""
Merchant Container Models
Narvest Platform - Porto Architecture
Contains: Merchant, MerchantCategory, MerchantTransaction, Settlement models
Wealth-Backed Purchase Network
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from ship.Containers.Core.models import BaseModel, User, Tenant


class MerchantCategory(BaseModel):
    """Merchant Category Code (MCC)"""
    code = models.CharField(_('کد MCC'), max_length=10, unique=True)
    name = models.CharField(_('نام دسته'), max_length=200)
    name_en = models.CharField(_('نام انگلیسی'), max_length=200, blank=True)
    description = models.TextField(_('توضیحات'), blank=True)
    
    # Risk Settings
    is_restricted = models.BooleanField(_('محدود'), default=False)
    daily_limit = models.DecimalField(
        _('سقف روزانه'),
        max_digits=15, decimal_places=0,
        null=True, blank=True
    )
    credit_allowed = models.BooleanField(_('خرید اعتباری مجاز'), default=True)
    cashback_percentage = models.DecimalField(
        _('درصد کش‌بک'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    icon = models.CharField(_('آیکون'), max_length=50, blank=True)
    is_active = models.BooleanField(_('فعال'), default=True)

    class Meta:
        verbose_name = _('دسته‌بندی پذیرنده')
        verbose_name_plural = _('دسته‌بندی‌های پذیرندگان')

    def __str__(self):
        return f"{self.code} - {self.name}"


class Merchant(BaseModel):
    """Merchant (acceptor) in the network"""
    class MerchantStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار تایید')
        ACTIVE = 'active', _('فعال')
        SUSPENDED = 'suspended', _('معلق')
        BLACKLISTED = 'blacklisted', _('لیست سیاه')
        INACTIVE = 'inactive', _('غیرفعال')

    # Basic Information
    name = models.CharField(_('نام فروشگاه'), max_length=200)
    name_en = models.CharField(_('نام انگلیسی'), max_length=200, blank=True)
    brand_name = models.CharField(_('نام برند'), max_length=200, blank=True)
    logo = models.ImageField(_('لوگو'), upload_to='merchants/logos/', null=True, blank=True)
    
    # Business Details
    merchant_id = models.CharField(_('شناسه پذیرنده'), max_length=50, unique=True)
    category = models.ForeignKey(
        MerchantCategory,
        on_delete=models.PROTECT,
        related_name='merchants',
        verbose_name=_('دسته‌بندی')
    )
    national_id = models.CharField(_('شناسه ملی/کد اقتصادی'), max_length=20, blank=True)
    
    # Contact
    phone = models.CharField(_('تلفن'), max_length=20, blank=True)
    email = models.EmailField(_('ایمیل'), blank=True)
    website = models.URLField(_('وب‌سایت'), blank=True)
    address = models.TextField(_('آدرس'), blank=True)
    city = models.CharField(_('شهر'), max_length=100, blank=True)
    postal_code = models.CharField(_('کد پستی'), max_length=20, blank=True)
    
    # Status
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=MerchantStatus.choices,
        default=MerchantStatus.PENDING
    )
    
    # Settlement Account
    settlement_iban = models.CharField(_('شبای تسویه'), max_length=30, blank=True)
    settlement_bank_name = models.CharField(_('نام بانک'), max_length=100, blank=True)
    
    # Commission & Fees
    commission_rate = models.DecimalField(
        _('نرخ کمیسیون'),
        max_digits=5, decimal_places=2,
        default=2.5
    )
    fixed_fee = models.DecimalField(
        _('کارمزد ثابت'),
        max_digits=10, decimal_places=0,
        default=0
    )
    
    # Cashback for customers
    cashback_enabled = models.BooleanField(_('کش‌بک فعال'), default=False)
    cashback_percentage = models.DecimalField(
        _('درصد کش‌بک'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    # Limits
    daily_transaction_limit = models.DecimalField(
        _('سقف تراکنش روزانه'),
        max_digits=20, decimal_places=0,
        default=100000000
    )
    single_transaction_limit = models.DecimalField(
        _('سقف هر تراکنش'),
        max_digits=15, decimal_places=0,
        default=10000000
    )
    
    # Settlement Settings
    settlement_cycle = models.CharField(
        _('چرخه تسویه'),
        max_length=10,
        choices=[
            ('T+0', _('همان روز')),
            ('T+1', _('یک روز کاری')),
            ('T+2', _('دو روز کاری')),
            ('weekly', _('هفتگی')),
        ],
        default='T+1'
    )
    
    # Statistics
    total_transactions = models.PositiveIntegerField(_('تعداد تراکنش‌ها'), default=0)
    total_volume = models.DecimalField(
        _('حجم کل تراکنش‌ها'),
        max_digits=25, decimal_places=0,
        default=0
    )
    
    # Contract
    contract_start = models.DateField(_('شروع قرارداد'), null=True, blank=True)
    contract_end = models.DateField(_('پایان قرارداد'), null=True, blank=True)
    
    # Admin User
    admin_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='managed_merchants',
        verbose_name=_('ادمین پذیرنده')
    )

    class Meta:
        verbose_name = _('پذیرنده')
        verbose_name_plural = _('پذیرندگان')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.merchant_id})"


class MerchantGroup(BaseModel):
    """Group of merchants assigned to specific tenants"""
    name = models.CharField(_('نام گروه'), max_length=200)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='merchant_groups',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    merchants = models.ManyToManyField(
        Merchant,
        related_name='groups',
        verbose_name=_('پذیرندگان')
    )
    description = models.TextField(_('توضیحات'), blank=True)
    is_active = models.BooleanField(_('فعال'), default=True)

    class Meta:
        verbose_name = _('گروه پذیرندگان')
        verbose_name_plural = _('گروه‌های پذیرندگان')

    def __str__(self):
        return self.name


class MerchantTransaction(BaseModel):
    """Transaction with merchant"""
    class TransactionStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        AUTHORIZED = 'authorized', _('مجوز داده شده')
        CAPTURED = 'captured', _('نهایی شده')
        SETTLED = 'settled', _('تسویه شده')
        REFUNDED = 'refunded', _('برگشت داده شده')
        PARTIALLY_REFUNDED = 'partially_refunded', _('برگشت جزئی')
        CANCELLED = 'cancelled', _('لغو شده')
        FAILED = 'failed', _('ناموفق')
        DISPUTED = 'disputed', _('اختلاف')
    
    class PaymentMethod(models.TextChoices):
        WALLET = 'wallet', _('کیف پول')
        CREDIT = 'credit', _('اعتباری')
        CARD = 'card', _('کارت')
        MIXED = 'mixed', _('ترکیبی')

    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('پذیرنده')
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='merchant_transactions',
        verbose_name=_('کاربر')
    )
    
    # Transaction Details
    reference_number = models.CharField(_('شماره مرجع'), max_length=100, unique=True)
    terminal_id = models.CharField(_('شناسه ترمینال'), max_length=50, blank=True)
    
    payment_method = models.CharField(
        _('روش پرداخت'),
        max_length=20,
        choices=PaymentMethod.choices
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=TransactionStatus.choices,
        default=TransactionStatus.PENDING
    )
    
    # Amounts
    gross_amount = models.DecimalField(_('مبلغ ناخالص'), max_digits=15, decimal_places=0)
    discount_amount = models.DecimalField(_('تخفیف'), max_digits=15, decimal_places=0, default=0)
    net_amount = models.DecimalField(_('مبلغ خالص'), max_digits=15, decimal_places=0)
    
    # Commission
    commission_amount = models.DecimalField(_('کمیسیون'), max_digits=15, decimal_places=0, default=0)
    fixed_fee_amount = models.DecimalField(_('کارمزد ثابت'), max_digits=10, decimal_places=0, default=0)
    
    # Cashback
    cashback_amount = models.DecimalField(_('کش‌بک'), max_digits=15, decimal_places=0, default=0)
    
    # Payment Breakdown
    wallet_amount = models.DecimalField(_('از کیف پول'), max_digits=15, decimal_places=0, default=0)
    credit_amount = models.DecimalField(_('از اعتبار'), max_digits=15, decimal_places=0, default=0)
    card_amount = models.DecimalField(_('از کارت'), max_digits=15, decimal_places=0, default=0)
    
    # Settlement
    settlement_amount = models.DecimalField(
        _('مبلغ تسویه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    settled_at = models.DateTimeField(_('تاریخ تسویه'), null=True, blank=True)
    settlement_reference = models.CharField(_('شماره تسویه'), max_length=100, blank=True)
    
    # Refund
    refunded_amount = models.DecimalField(_('مبلغ برگشتی'), max_digits=15, decimal_places=0, default=0)
    refunded_at = models.DateTimeField(_('تاریخ برگشت'), null=True, blank=True)
    
    # Additional Info
    description = models.CharField(_('توضیحات'), max_length=500, blank=True)
    receipt_number = models.CharField(_('شماره فاکتور'), max_length=100, blank=True)

    class Meta:
        verbose_name = _('تراکنش پذیرنده')
        verbose_name_plural = _('تراکنش‌های پذیرنده')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['merchant', 'status']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['reference_number']),
        ]

    def __str__(self):
        return f"{self.reference_number} - {self.merchant.name}"

    def calculate_commission(self):
        """Calculate merchant commission"""
        self.commission_amount = self.net_amount * (self.merchant.commission_rate / 100)
        self.fixed_fee_amount = self.merchant.fixed_fee
        self.settlement_amount = (
            self.net_amount -
            self.commission_amount -
            self.fixed_fee_amount
        )
        return self


class Settlement(BaseModel):
    """Settlement record for merchants"""
    class SettlementStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        PROCESSING = 'processing', _('در حال پردازش')
        COMPLETED = 'completed', _('تکمیل شده')
        FAILED = 'failed', _('ناموفق')

    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.CASCADE,
        related_name='settlements',
        verbose_name=_('پذیرنده')
    )
    
    settlement_date = models.DateField(_('تاریخ تسویه'))
    period_start = models.DateField(_('شروع دوره'))
    period_end = models.DateField(_('پایان دوره'))
    
    # Amounts
    total_transactions = models.PositiveIntegerField(_('تعداد تراکنش‌ها'), default=0)
    gross_amount = models.DecimalField(_('مبلغ ناخالص'), max_digits=20, decimal_places=0)
    total_commission = models.DecimalField(_('کل کمیسیون'), max_digits=15, decimal_places=0, default=0)
    total_fees = models.DecimalField(_('کل کارمزد'), max_digits=15, decimal_places=0, default=0)
    total_refunds = models.DecimalField(_('کل برگشتی'), max_digits=15, decimal_places=0, default=0)
    net_amount = models.DecimalField(_('مبلغ خالص'), max_digits=20, decimal_places=0)
    
    # Status
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=SettlementStatus.choices,
        default=SettlementStatus.PENDING
    )
    
    # Payment
    payment_reference = models.CharField(_('شماره پیگیری پرداخت'), max_length=100, blank=True)
    paid_at = models.DateTimeField(_('تاریخ پرداخت'), null=True, blank=True)
    
    # Report
    report_file = models.FileField(
        _('فایل گزارش'),
        upload_to='settlements/reports/',
        null=True, blank=True
    )

    class Meta:
        verbose_name = _('تسویه')
        verbose_name_plural = _('تسویه‌ها')
        ordering = ['-settlement_date']

    def __str__(self):
        return f"{self.merchant.name} - {self.settlement_date}"


class Dispute(BaseModel):
    """Transaction dispute management"""
    class DisputeStatus(models.TextChoices):
        OPEN = 'open', _('باز')
        INVESTIGATING = 'investigating', _('در حال بررسی')
        RESOLVED_MERCHANT = 'resolved_merchant', _('به نفع پذیرنده')
        RESOLVED_CUSTOMER = 'resolved_customer', _('به نفع مشتری')
        CLOSED = 'closed', _('بسته')

    transaction = models.ForeignKey(
        MerchantTransaction,
        on_delete=models.CASCADE,
        related_name='disputes',
        verbose_name=_('تراکنش')
    )
    
    reason = models.TextField(_('دلیل اختلاف'))
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=DisputeStatus.choices,
        default=DisputeStatus.OPEN
    )
    
    resolution = models.TextField(_('نتیجه'), blank=True)
    resolved_at = models.DateTimeField(_('تاریخ حل'), null=True, blank=True)
    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='resolved_disputes',
        verbose_name=_('حل‌کننده')
    )
    
    refund_amount = models.DecimalField(
        _('مبلغ برگشتی'),
        max_digits=15, decimal_places=0,
        default=0
    )

    class Meta:
        verbose_name = _('اختلاف')
        verbose_name_plural = _('اختلافات')
        ordering = ['-created_at']

    def __str__(self):
        return f"Dispute - {self.transaction.reference_number}"
