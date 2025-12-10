"""
Banking Container Models
Narvest Platform - Porto Architecture
Contains: BankAccount, Wallet, Card, BankTransaction models
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from ship.Containers.Core.models import BaseModel, User, Tenant


class Bank(BaseModel):
    """Bank definitions for account linking"""
    name = models.CharField(_('نام بانک'), max_length=100)
    name_en = models.CharField(_('نام انگلیسی'), max_length=100, blank=True)
    code = models.CharField(_('کد بانک'), max_length=10, unique=True)
    swift_code = models.CharField(_('کد سوییفت'), max_length=20, blank=True)
    logo = models.ImageField(_('لوگو'), upload_to='banks/logos/', null=True, blank=True)
    is_active = models.BooleanField(_('فعال'), default=True)
    
    # API Integration
    api_endpoint = models.URLField(_('آدرس API'), blank=True)
    supports_instant_transfer = models.BooleanField(_('انتقال آنی'), default=False)

    class Meta:
        verbose_name = _('بانک')
        verbose_name_plural = _('بانک‌ها')

    def __str__(self):
        return self.name


class BankAccount(BaseModel):
    """User's bank account"""
    class AccountType(models.TextChoices):
        CHECKING = 'checking', _('جاری')
        SAVINGS = 'savings', _('پس‌انداز')
        INVESTMENT = 'investment', _('سرمایه‌گذاری')
    
    class AccountStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار تایید')
        ACTIVE = 'active', _('فعال')
        SUSPENDED = 'suspended', _('معلق')
        CLOSED = 'closed', _('بسته')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bank_accounts',
        verbose_name=_('کاربر')
    )
    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT,
        related_name='accounts',
        verbose_name=_('بانک')
    )
    
    account_number = models.CharField(_('شماره حساب'), max_length=50)
    iban = models.CharField(_('شبا'), max_length=30, unique=True)
    account_type = models.CharField(
        _('نوع حساب'),
        max_length=20,
        choices=AccountType.choices,
        default=AccountType.CHECKING
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=AccountStatus.choices,
        default=AccountStatus.PENDING
    )
    
    is_default = models.BooleanField(_('حساب پیش‌فرض'), default=False)
    is_verified = models.BooleanField(_('تایید شده'), default=False)
    verified_at = models.DateTimeField(_('تاریخ تایید'), null=True, blank=True)
    
    # For salary deposit
    is_salary_account = models.BooleanField(_('حساب حقوق'), default=False)

    class Meta:
        verbose_name = _('حساب بانکی')
        verbose_name_plural = _('حساب‌های بانکی')

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.bank.name} - {self.iban[-8:]}"


class Wallet(BaseModel):
    """User's digital wallet"""
    class WalletType(models.TextChoices):
        MAIN = 'main', _('کیف پول اصلی')
        SAVINGS = 'savings', _('پس‌انداز')
        WELFARE = 'welfare', _('رفاهیات')
        CREDIT = 'credit', _('اعتباری')
    
    class WalletStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        SUSPENDED = 'suspended', _('معلق')
        FROZEN = 'frozen', _('مسدود')
        CLOSED = 'closed', _('بسته')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='wallets',
        verbose_name=_('کاربر')
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='wallets',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    
    wallet_type = models.CharField(
        _('نوع کیف پول'),
        max_length=20,
        choices=WalletType.choices,
        default=WalletType.MAIN
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=WalletStatus.choices,
        default=WalletStatus.ACTIVE
    )
    
    # Balance
    balance = models.DecimalField(
        _('موجودی'),
        max_digits=20, decimal_places=0,
        default=0
    )
    blocked_balance = models.DecimalField(
        _('موجودی مسدود'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Credit (for credit wallet type)
    credit_enabled = models.BooleanField(_('اعتبار فعال'), default=False)
    credit_limit = models.DecimalField(
        _('سقف اعتبار'),
        max_digits=20, decimal_places=0,
        default=0
    )
    credit_used = models.DecimalField(
        _('اعتبار استفاده شده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Limits
    daily_transfer_limit = models.DecimalField(
        _('سقف انتقال روزانه'),
        max_digits=15, decimal_places=0,
        default=50000000
    )
    daily_purchase_limit = models.DecimalField(
        _('سقف خرید روزانه'),
        max_digits=15, decimal_places=0,
        default=100000000
    )
    
    # Statistics
    total_deposited = models.DecimalField(_('کل واریز'), max_digits=20, decimal_places=0, default=0)
    total_withdrawn = models.DecimalField(_('کل برداشت'), max_digits=20, decimal_places=0, default=0)

    class Meta:
        verbose_name = _('کیف پول')
        verbose_name_plural = _('کیف پول‌ها')
        unique_together = ['user', 'wallet_type', 'tenant']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_wallet_type_display()}"

    @property
    def available_balance(self):
        return self.balance - self.blocked_balance

    @property
    def available_credit(self):
        return self.credit_limit - self.credit_used


class Card(BaseModel):
    """Physical or virtual card"""
    class CardType(models.TextChoices):
        DEBIT = 'debit', _('نقدی')
        CREDIT = 'credit', _('اعتباری')
        PREPAID = 'prepaid', _('پیش‌پرداخت')
        VIRTUAL = 'virtual', _('مجازی')
    
    class CardStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار صدور')
        ACTIVE = 'active', _('فعال')
        INACTIVE = 'inactive', _('غیرفعال')
        BLOCKED = 'blocked', _('مسدود')
        EXPIRED = 'expired', _('منقضی')
        CANCELLED = 'cancelled', _('باطل شده')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='cards',
        verbose_name=_('کاربر')
    )
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='cards',
        verbose_name=_('کیف پول')
    )
    
    card_number = models.CharField(_('شماره کارت'), max_length=19)
    card_type = models.CharField(
        _('نوع کارت'),
        max_length=20,
        choices=CardType.choices,
        default=CardType.DEBIT
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=CardStatus.choices,
        default=CardStatus.PENDING
    )
    
    expiry_date = models.DateField(_('تاریخ انقضا'))
    cvv2_hash = models.CharField(_('CVV2 هش شده'), max_length=128, blank=True)
    
    # Pin Management
    pin_set = models.BooleanField(_('پین تنظیم شده'), default=False)
    pin_attempts = models.PositiveIntegerField(_('تعداد تلاش پین'), default=0)
    pin_blocked_until = models.DateTimeField(_('مسدود تا'), null=True, blank=True)
    
    # Limits
    daily_limit = models.DecimalField(_('سقف روزانه'), max_digits=15, decimal_places=0, default=50000000)
    monthly_limit = models.DecimalField(_('سقف ماهانه'), max_digits=15, decimal_places=0, default=500000000)
    per_transaction_limit = models.DecimalField(_('سقف هر تراکنش'), max_digits=15, decimal_places=0, default=10000000)
    
    # Statistics
    daily_used = models.DecimalField(_('مصرف روزانه'), max_digits=15, decimal_places=0, default=0)
    monthly_used = models.DecimalField(_('مصرف ماهانه'), max_digits=15, decimal_places=0, default=0)
    
    # Physical Card Info
    is_physical = models.BooleanField(_('کارت فیزیکی'), default=True)
    delivery_address = models.TextField(_('آدرس تحویل'), blank=True)
    delivered_at = models.DateTimeField(_('تاریخ تحویل'), null=True, blank=True)
    
    # Activation
    activated_at = models.DateTimeField(_('تاریخ فعال‌سازی'), null=True, blank=True)

    class Meta:
        verbose_name = _('کارت')
        verbose_name_plural = _('کارت‌ها')

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.card_number[-4:]}"

    @property
    def masked_number(self):
        """Return masked card number for display"""
        return f"{self.card_number[:4]} **** **** {self.card_number[-4:]}"


class WalletTransaction(BaseModel):
    """Wallet transaction record"""
    class TransactionType(models.TextChoices):
        DEPOSIT = 'deposit', _('واریز')
        WITHDRAWAL = 'withdrawal', _('برداشت')
        TRANSFER_IN = 'transfer_in', _('دریافت انتقالی')
        TRANSFER_OUT = 'transfer_out', _('انتقال')
        PURCHASE = 'purchase', _('خرید')
        REFUND = 'refund', _('برگشت')
        FEE = 'fee', _('کارمزد')
        WELFARE = 'welfare', _('رفاهیات')
        SALARY = 'salary', _('حقوق')
        EWA = 'ewa', _('EWA')
        CREDIT_PAYMENT = 'credit_payment', _('پرداخت اعتبار')
        CASHBACK = 'cashback', _('کش‌بک')
    
    class TransactionStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        PROCESSING = 'processing', _('در حال پردازش')
        COMPLETED = 'completed', _('تکمیل شده')
        FAILED = 'failed', _('ناموفق')
        CANCELLED = 'cancelled', _('لغو شده')
        REVERSED = 'reversed', _('برگشت خورده')

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('کیف پول')
    )
    
    transaction_type = models.CharField(
        _('نوع تراکنش'),
        max_length=20,
        choices=TransactionType.choices
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=TransactionStatus.choices,
        default=TransactionStatus.PENDING
    )
    
    amount = models.DecimalField(_('مبلغ'), max_digits=20, decimal_places=0)
    fee = models.DecimalField(_('کارمزد'), max_digits=15, decimal_places=0, default=0)
    balance_before = models.DecimalField(_('موجودی قبل'), max_digits=20, decimal_places=0, default=0)
    balance_after = models.DecimalField(_('موجودی بعد'), max_digits=20, decimal_places=0, default=0)
    
    # Reference
    reference_number = models.CharField(_('شماره پیگیری'), max_length=100, unique=True)
    external_reference = models.CharField(_('شماره پیگیری خارجی'), max_length=100, blank=True)
    
    # Related transactions
    related_transaction = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='related_to',
        verbose_name=_('تراکنش مرتبط')
    )
    
    # Merchant info (for purchases)
    merchant_name = models.CharField(_('نام فروشگاه'), max_length=200, blank=True)
    merchant_id = models.CharField(_('شناسه فروشگاه'), max_length=50, blank=True)
    
    description = models.TextField(_('توضیحات'), blank=True)

    class Meta:
        verbose_name = _('تراکنش کیف پول')
        verbose_name_plural = _('تراکنش‌های کیف پول')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['wallet', 'status']),
            models.Index(fields=['reference_number']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.reference_number} - {self.get_transaction_type_display()}"


class BankTransfer(BaseModel):
    """Bank transfer record (SATNA, PAYA, POL)"""
    class TransferType(models.TextChoices):
        SATNA = 'satna', _('ساتنا')
        PAYA = 'paya', _('پایا')
        POL = 'pol', _('پل')
        CARD_TO_CARD = 'card_to_card', _('کارت به کارت')
        INTERNAL = 'internal', _('داخلی')
    
    class TransferStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        PROCESSING = 'processing', _('در حال پردازش')
        COMPLETED = 'completed', _('تکمیل شده')
        FAILED = 'failed', _('ناموفق')
        CANCELLED = 'cancelled', _('لغو شده')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bank_transfers',
        verbose_name=_('کاربر')
    )
    
    transfer_type = models.CharField(
        _('نوع انتقال'),
        max_length=20,
        choices=TransferType.choices
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=TransferStatus.choices,
        default=TransferStatus.PENDING
    )
    
    # Source
    source_wallet = models.ForeignKey(
        Wallet,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='outgoing_transfers',
        verbose_name=_('کیف پول مبدا')
    )
    source_account = models.ForeignKey(
        BankAccount,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='outgoing_transfers',
        verbose_name=_('حساب مبدا')
    )
    
    # Destination
    destination_iban = models.CharField(_('شبای مقصد'), max_length=30)
    destination_name = models.CharField(_('نام صاحب حساب'), max_length=200)
    destination_bank_code = models.CharField(_('کد بانک مقصد'), max_length=10, blank=True)
    
    # Amount
    amount = models.DecimalField(_('مبلغ'), max_digits=20, decimal_places=0)
    fee = models.DecimalField(_('کارمزد'), max_digits=15, decimal_places=0, default=0)
    
    # Reference
    reference_number = models.CharField(_('شماره پیگیری'), max_length=100, unique=True)
    tracking_id = models.CharField(_('شناسه رهگیری'), max_length=100, blank=True)
    
    description = models.CharField(_('شرح'), max_length=500, blank=True)
    
    # Timestamps
    processed_at = models.DateTimeField(_('زمان پردازش'), null=True, blank=True)
    completed_at = models.DateTimeField(_('زمان تکمیل'), null=True, blank=True)

    class Meta:
        verbose_name = _('انتقال بانکی')
        verbose_name_plural = _('انتقال‌های بانکی')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference_number} - {self.get_transfer_type_display()}"
