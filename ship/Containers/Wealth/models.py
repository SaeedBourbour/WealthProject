"""
Wealth Container Models
Narvest Platform - Porto Architecture
Contains: Portfolio, Asset, Fund, Investment models
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from decimal import Decimal
from ship.Containers.Core.models import BaseModel, User, Tenant


class AssetClass(BaseModel):
    """Asset class definitions (Fixed Income, Equity, Gold, etc.)"""
    class AssetType(models.TextChoices):
        FIXED_INCOME = 'fixed_income', _('درآمد ثابت')
        EQUITY = 'equity', _('سهامی')
        GOLD = 'gold', _('طلا')
        CRYPTO = 'crypto', _('رمزارز')
        REAL_ESTATE = 'real_estate', _('املاک')
        COMMODITY = 'commodity', _('کالا')
        TREASURY = 'treasury', _('اوراق خزانه')
        ETF = 'etf', _('ETF')
        MIXED = 'mixed', _('مختلط')

    name = models.CharField(_('نام طبقه دارایی'), max_length=100)
    name_en = models.CharField(_('نام انگلیسی'), max_length=100, blank=True)
    asset_type = models.CharField(
        _('نوع دارایی'),
        max_length=20,
        choices=AssetType.choices
    )
    description = models.TextField(_('توضیحات'), blank=True)
    
    # Risk & LTV Settings
    risk_level = models.PositiveIntegerField(
        _('سطح ریسک'),
        validators=[MinValueValidator(1)],
        default=1,
        help_text=_('۱ = کم‌ریسک، ۵ = پرریسک')
    )
    ltv_ratio = models.DecimalField(
        _('نسبت LTV'),
        max_digits=5, decimal_places=2,
        default=0.50,
        help_text=_('نسبت وام به ارزش دارایی')
    )
    volatility = models.DecimalField(
        _('نوسان'),
        max_digits=5, decimal_places=2,
        default=0.10
    )
    
    is_active = models.BooleanField(_('فعال'), default=True)
    icon = models.ImageField(_('آیکون'), upload_to='assets/icons/', null=True, blank=True)

    class Meta:
        verbose_name = _('طبقه دارایی')
        verbose_name_plural = _('طبقات دارایی')

    def __str__(self):
        return self.name


class Fund(BaseModel):
    """Investment Fund definition"""
    class FundStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        SUSPENDED = 'suspended', _('معلق')
        LIQUIDATING = 'liquidating', _('در حال تسویه')
        CLOSED = 'closed', _('بسته')

    name = models.CharField(_('نام صندوق'), max_length=200)
    name_en = models.CharField(_('نام انگلیسی'), max_length=200, blank=True)
    symbol = models.CharField(_('نماد'), max_length=20, unique=True)
    asset_class = models.ForeignKey(
        AssetClass,
        on_delete=models.PROTECT,
        related_name='funds',
        verbose_name=_('طبقه دارایی')
    )
    
    # Fund Details
    fund_manager = models.CharField(_('مدیر صندوق'), max_length=200, blank=True)
    inception_date = models.DateField(_('تاریخ تاسیس'), null=True, blank=True)
    total_aum = models.DecimalField(
        _('ارزش کل دارایی‌ها'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # NAV Information
    current_nav = models.DecimalField(
        _('NAV فعلی'),
        max_digits=15, decimal_places=0,
        default=10000
    )
    nav_date = models.DateField(_('تاریخ NAV'), null=True, blank=True)
    
    # Performance
    daily_return = models.DecimalField(_('بازده روزانه'), max_digits=8, decimal_places=4, default=0)
    weekly_return = models.DecimalField(_('بازده هفتگی'), max_digits=8, decimal_places=4, default=0)
    monthly_return = models.DecimalField(_('بازده ماهانه'), max_digits=8, decimal_places=4, default=0)
    yearly_return = models.DecimalField(_('بازده سالانه'), max_digits=8, decimal_places=4, default=0)
    
    # Fees
    management_fee = models.DecimalField(
        _('کارمزد مدیریت'),
        max_digits=5, decimal_places=2,
        default=0
    )
    subscription_fee = models.DecimalField(
        _('کارمزد صدور'),
        max_digits=5, decimal_places=2,
        default=0
    )
    redemption_fee = models.DecimalField(
        _('کارمزد ابطال'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    # Settings
    min_investment = models.DecimalField(
        _('حداقل سرمایه‌گذاری'),
        max_digits=15, decimal_places=0,
        default=1000000
    )
    max_investment = models.DecimalField(
        _('حداکثر سرمایه‌گذاری'),
        max_digits=20, decimal_places=0,
        null=True, blank=True
    )
    settlement_days = models.PositiveIntegerField(_('روزهای تسویه'), default=2)
    
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=FundStatus.choices,
        default=FundStatus.ACTIVE
    )
    
    # Display
    logo = models.ImageField(_('لوگو'), upload_to='funds/logos/', null=True, blank=True)
    description = models.TextField(_('توضیحات'), blank=True)

    class Meta:
        verbose_name = _('صندوق')
        verbose_name_plural = _('صندوق‌ها')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.symbol})"


class NAVHistory(BaseModel):
    """Historical NAV data for funds"""
    fund = models.ForeignKey(
        Fund,
        on_delete=models.CASCADE,
        related_name='nav_history',
        verbose_name=_('صندوق')
    )
    date = models.DateField(_('تاریخ'))
    nav = models.DecimalField(_('NAV'), max_digits=15, decimal_places=0)
    issue_nav = models.DecimalField(_('NAV صدور'), max_digits=15, decimal_places=0, null=True)
    cancel_nav = models.DecimalField(_('NAV ابطال'), max_digits=15, decimal_places=0, null=True)
    units_outstanding = models.DecimalField(_('واحدهای در جریان'), max_digits=20, decimal_places=4, default=0)

    class Meta:
        verbose_name = _('تاریخچه NAV')
        verbose_name_plural = _('تاریخچه NAV')
        unique_together = ['fund', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.fund.symbol} - {self.date}"


class Portfolio(BaseModel):
    """User's investment portfolio"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='portfolio',
        verbose_name=_('کاربر')
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='portfolios',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    
    # Portfolio Summary
    total_value = models.DecimalField(
        _('ارزش کل پرتفوی'),
        max_digits=20, decimal_places=0,
        default=0
    )
    total_cost = models.DecimalField(
        _('هزینه کل'),
        max_digits=20, decimal_places=0,
        default=0
    )
    total_profit_loss = models.DecimalField(
        _('سود/زیان کل'),
        max_digits=20, decimal_places=0,
        default=0
    )
    profit_loss_percentage = models.DecimalField(
        _('درصد سود/زیان'),
        max_digits=8, decimal_places=2,
        default=0
    )
    
    # Credit Information
    available_credit = models.DecimalField(
        _('اعتبار قابل استفاده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    used_credit = models.DecimalField(
        _('اعتبار استفاده شده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    credit_limit = models.DecimalField(
        _('سقف اعتبار'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Risk Metrics
    risk_score = models.DecimalField(
        _('نمره ریسک'),
        max_digits=5, decimal_places=2,
        default=0
    )
    financial_wellness_score = models.DecimalField(
        _('نمره سلامت مالی'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    last_calculated_at = models.DateTimeField(_('آخرین محاسبه'), null=True, blank=True)

    class Meta:
        verbose_name = _('پرتفوی')
        verbose_name_plural = _('پرتفوی‌ها')

    def __str__(self):
        return f"Portfolio - {self.user.get_full_name()}"

    def calculate_totals(self):
        """Calculate portfolio totals from holdings"""
        holdings = self.holdings.filter(is_deleted=False)
        self.total_value = sum(h.current_value for h in holdings)
        self.total_cost = sum(h.total_cost for h in holdings)
        self.total_profit_loss = self.total_value - self.total_cost
        if self.total_cost > 0:
            self.profit_loss_percentage = (self.total_profit_loss / self.total_cost) * 100
        self.calculate_credit_limit()
        return self

    def calculate_credit_limit(self):
        """Calculate credit limit based on holdings LTV"""
        holdings = self.holdings.filter(is_deleted=False)
        total_credit = sum(
            h.current_value * h.fund.asset_class.ltv_ratio
            for h in holdings if h.fund
        )
        self.credit_limit = total_credit
        self.available_credit = total_credit - self.used_credit


class Holding(BaseModel):
    """Individual fund holding in portfolio"""
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='holdings',
        verbose_name=_('پرتفوی')
    )
    fund = models.ForeignKey(
        Fund,
        on_delete=models.PROTECT,
        related_name='holdings',
        verbose_name=_('صندوق')
    )
    
    # Position
    units = models.DecimalField(
        _('تعداد واحد'),
        max_digits=20, decimal_places=4,
        default=0
    )
    average_cost = models.DecimalField(
        _('قیمت میانگین'),
        max_digits=15, decimal_places=0,
        default=0
    )
    total_cost = models.DecimalField(
        _('هزینه کل'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Current Value
    current_value = models.DecimalField(
        _('ارزش فعلی'),
        max_digits=20, decimal_places=0,
        default=0
    )
    profit_loss = models.DecimalField(
        _('سود/زیان'),
        max_digits=20, decimal_places=0,
        default=0
    )
    profit_loss_percentage = models.DecimalField(
        _('درصد سود/زیان'),
        max_digits=8, decimal_places=2,
        default=0
    )
    
    # Credit
    is_collateral = models.BooleanField(_('وثیقه شده'), default=False)
    collateral_amount = models.DecimalField(
        _('مبلغ وثیقه'),
        max_digits=20, decimal_places=0,
        default=0
    )

    class Meta:
        verbose_name = _('دارایی')
        verbose_name_plural = _('دارایی‌ها')
        unique_together = ['portfolio', 'fund']

    def __str__(self):
        return f"{self.portfolio.user.get_full_name()} - {self.fund.symbol}"

    def update_value(self):
        """Update holding value based on current NAV"""
        if self.fund:
            self.current_value = self.units * self.fund.current_nav
            self.profit_loss = self.current_value - self.total_cost
            if self.total_cost > 0:
                self.profit_loss_percentage = (self.profit_loss / self.total_cost) * 100


class Transaction(BaseModel):
    """Investment transaction record"""
    class TransactionType(models.TextChoices):
        BUY = 'buy', _('خرید')
        SELL = 'sell', _('فروش')
        SUBSCRIBE = 'subscribe', _('صدور')
        REDEEM = 'redeem', _('ابطال')
        DIVIDEND = 'dividend', _('سود')
        TRANSFER_IN = 'transfer_in', _('انتقال ورودی')
        TRANSFER_OUT = 'transfer_out', _('انتقال خروجی')
        WELFARE_CONVERT = 'welfare_convert', _('تبدیل رفاهیات')
    
    class TransactionStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        PROCESSING = 'processing', _('در حال پردازش')
        COMPLETED = 'completed', _('تکمیل شده')
        FAILED = 'failed', _('ناموفق')
        CANCELLED = 'cancelled', _('لغو شده')

    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('پرتفوی')
    )
    fund = models.ForeignKey(
        Fund,
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name=_('صندوق')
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
    
    # Amount
    amount = models.DecimalField(
        _('مبلغ'),
        max_digits=20, decimal_places=0
    )
    units = models.DecimalField(
        _('تعداد واحد'),
        max_digits=20, decimal_places=4,
        null=True, blank=True
    )
    nav = models.DecimalField(
        _('NAV'),
        max_digits=15, decimal_places=0,
        null=True, blank=True
    )
    
    # Fees
    fee_amount = models.DecimalField(
        _('کارمزد'),
        max_digits=15, decimal_places=0,
        default=0
    )
    net_amount = models.DecimalField(
        _('مبلغ خالص'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Reference
    reference_number = models.CharField(_('شماره مرجع'), max_length=100, unique=True)
    external_reference = models.CharField(_('شماره مرجع خارجی'), max_length=100, blank=True)
    notes = models.TextField(_('یادداشت'), blank=True)
    
    # Settlement
    settlement_date = models.DateField(_('تاریخ تسویه'), null=True, blank=True)
    settled_at = models.DateTimeField(_('زمان تسویه'), null=True, blank=True)

    class Meta:
        verbose_name = _('تراکنش')
        verbose_name_plural = _('تراکنش‌ها')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['portfolio', 'status']),
            models.Index(fields=['reference_number']),
        ]

    def __str__(self):
        return f"{self.reference_number} - {self.get_transaction_type_display()}"


class SavingGoal(BaseModel):
    """Goal-based saving feature"""
    class GoalStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        PAUSED = 'paused', _('متوقف')
        COMPLETED = 'completed', _('تکمیل شده')
        CANCELLED = 'cancelled', _('لغو شده')

    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='saving_goals',
        verbose_name=_('پرتفوی')
    )
    name = models.CharField(_('نام هدف'), max_length=200)
    description = models.TextField(_('توضیحات'), blank=True)
    icon = models.CharField(_('آیکون'), max_length=50, blank=True)
    
    target_amount = models.DecimalField(
        _('مبلغ هدف'),
        max_digits=20, decimal_places=0
    )
    current_amount = models.DecimalField(
        _('مبلغ فعلی'),
        max_digits=20, decimal_places=0,
        default=0
    )
    target_date = models.DateField(_('تاریخ هدف'), null=True, blank=True)
    
    # Auto-save settings
    auto_save_enabled = models.BooleanField(_('پس‌انداز خودکار'), default=False)
    auto_save_amount = models.DecimalField(
        _('مبلغ پس‌انداز خودکار'),
        max_digits=15, decimal_places=0,
        default=0
    )
    auto_save_from_salary_percentage = models.DecimalField(
        _('درصد از حقوق'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    # Target Fund
    target_fund = models.ForeignKey(
        Fund,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='saving_goals',
        verbose_name=_('صندوق هدف')
    )
    
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=GoalStatus.choices,
        default=GoalStatus.ACTIVE
    )

    class Meta:
        verbose_name = _('هدف پس‌انداز')
        verbose_name_plural = _('اهداف پس‌انداز')

    def __str__(self):
        return f"{self.portfolio.user.get_full_name()} - {self.name}"

    @property
    def progress_percentage(self):
        if self.target_amount > 0:
            return (self.current_amount / self.target_amount) * 100
        return 0
