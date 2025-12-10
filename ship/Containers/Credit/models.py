"""
Credit Container Models
Narvest Platform - Porto Architecture
Contains: CreditLine, CreditScore, Loan, CreditTransaction models
Asset-Backed Credit Engine
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from ship.Containers.Core.models import BaseModel, User, Tenant


class CreditScore(BaseModel):
    """User's credit score based on portfolio and salary"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='credit_score',
        verbose_name=_('کاربر')
    )
    
    # Overall Score
    score = models.PositiveIntegerField(
        _('نمره اعتبار'),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(1000)]
    )
    score_grade = models.CharField(
        _('رتبه'),
        max_length=5,
        default='N/A'
    )
    
    # Score Components
    portfolio_score = models.DecimalField(
        _('نمره پرتفوی'),
        max_digits=5, decimal_places=2,
        default=0
    )
    salary_score = models.DecimalField(
        _('نمره حقوق'),
        max_digits=5, decimal_places=2,
        default=0
    )
    payment_history_score = models.DecimalField(
        _('نمره سابقه پرداخت'),
        max_digits=5, decimal_places=2,
        default=0
    )
    debt_ratio_score = models.DecimalField(
        _('نمره نسبت بدهی'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    # Financial Metrics
    total_assets = models.DecimalField(
        _('کل دارایی‌ها'),
        max_digits=20, decimal_places=0,
        default=0
    )
    total_monthly_income = models.DecimalField(
        _('درآمد ماهانه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    total_debt = models.DecimalField(
        _('کل بدهی'),
        max_digits=20, decimal_places=0,
        default=0
    )
    debt_to_income_ratio = models.DecimalField(
        _('نسبت بدهی به درآمد'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    # Risk Assessment
    risk_level = models.CharField(
        _('سطح ریسک'),
        max_length=20,
        choices=[
            ('very_low', _('بسیار کم')),
            ('low', _('کم')),
            ('medium', _('متوسط')),
            ('high', _('بالا')),
            ('very_high', _('بسیار بالا')),
        ],
        default='medium'
    )
    
    # Timestamps
    last_calculated_at = models.DateTimeField(_('آخرین محاسبه'), null=True, blank=True)

    class Meta:
        verbose_name = _('نمره اعتبار')
        verbose_name_plural = _('نمرات اعتبار')

    def __str__(self):
        return f"{self.user.get_full_name()} - Score: {self.score}"

    def calculate_grade(self):
        """Calculate credit grade from score"""
        if self.score >= 800:
            self.score_grade = 'A+'
        elif self.score >= 700:
            self.score_grade = 'A'
        elif self.score >= 600:
            self.score_grade = 'B'
        elif self.score >= 500:
            self.score_grade = 'C'
        elif self.score >= 400:
            self.score_grade = 'D'
        else:
            self.score_grade = 'F'
        return self


class CreditLine(BaseModel):
    """User's credit line based on assets"""
    class CreditLineType(models.TextChoices):
        PORTFOLIO_BACKED = 'portfolio_backed', _('پشتوانه پرتفوی')
        SALARY_BACKED = 'salary_backed', _('پشتوانه حقوق')
        WELFARE_BACKED = 'welfare_backed', _('پشتوانه رفاهیات')
        COMBINED = 'combined', _('ترکیبی')
    
    class CreditLineStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        FROZEN = 'frozen', _('مسدود')
        MARGIN_CALL = 'margin_call', _('هشدار مارجین')
        SUSPENDED = 'suspended', _('معلق')
        CLOSED = 'closed', _('بسته')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='credit_lines',
        verbose_name=_('کاربر')
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='credit_lines',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    
    credit_type = models.CharField(
        _('نوع اعتبار'),
        max_length=20,
        choices=CreditLineType.choices,
        default=CreditLineType.PORTFOLIO_BACKED
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=CreditLineStatus.choices,
        default=CreditLineStatus.ACTIVE
    )
    
    # Credit Limits
    total_limit = models.DecimalField(
        _('سقف کل'),
        max_digits=20, decimal_places=0,
        default=0
    )
    used_amount = models.DecimalField(
        _('مبلغ استفاده شده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    available_amount = models.DecimalField(
        _('مبلغ قابل استفاده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Collateral Information
    collateral_value = models.DecimalField(
        _('ارزش وثیقه'),
        max_digits=20, decimal_places=0,
        default=0
    )
    current_ltv = models.DecimalField(
        _('LTV فعلی'),
        max_digits=5, decimal_places=2,
        default=0
    )
    max_ltv = models.DecimalField(
        _('حداکثر LTV'),
        max_digits=5, decimal_places=2,
        default=70
    )
    
    # Interest Rate
    interest_rate = models.DecimalField(
        _('نرخ سود'),
        max_digits=5, decimal_places=2,
        default=0
    )
    
    # Limits per operation
    daily_limit = models.DecimalField(
        _('سقف روزانه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    monthly_limit = models.DecimalField(
        _('سقف ماهانه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    
    # Risk thresholds
    margin_call_threshold = models.DecimalField(
        _('آستانه مارجین کال'),
        max_digits=5, decimal_places=2,
        default=80
    )
    liquidation_threshold = models.DecimalField(
        _('آستانه تسویه اجباری'),
        max_digits=5, decimal_places=2,
        default=90
    )
    
    # Activation
    activated_at = models.DateTimeField(_('تاریخ فعال‌سازی'), null=True, blank=True)
    expires_at = models.DateTimeField(_('تاریخ انقضا'), null=True, blank=True)

    class Meta:
        verbose_name = _('خط اعتباری')
        verbose_name_plural = _('خطوط اعتباری')

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_credit_type_display()}"

    def calculate_available(self):
        """Calculate available credit"""
        self.available_amount = self.total_limit - self.used_amount
        return self

    def check_margin_call(self):
        """Check if margin call should be triggered"""
        if self.collateral_value > 0:
            self.current_ltv = (self.used_amount / self.collateral_value) * 100
            if self.current_ltv >= self.liquidation_threshold:
                self.status = self.CreditLineStatus.FROZEN
            elif self.current_ltv >= self.margin_call_threshold:
                self.status = self.CreditLineStatus.MARGIN_CALL
        return self


class CreditCollateral(BaseModel):
    """Collateral items for credit line"""
    credit_line = models.ForeignKey(
        CreditLine,
        on_delete=models.CASCADE,
        related_name='collaterals',
        verbose_name=_('خط اعتباری')
    )
    
    # Collateral type
    collateral_type = models.CharField(
        _('نوع وثیقه'),
        max_length=50,
        choices=[
            ('portfolio_holding', _('دارایی پرتفوی')),
            ('salary', _('حقوق')),
            ('welfare', _('رفاهیات')),
            ('fixed_income_fund', _('صندوق درآمد ثابت')),
            ('gold', _('طلا')),
        ]
    )
    
    # Reference to holding if applicable
    holding_id = models.UUIDField(_('شناسه دارایی'), null=True, blank=True)
    
    # Valuation
    original_value = models.DecimalField(
        _('ارزش اولیه'),
        max_digits=20, decimal_places=0,
        default=0
    )
    current_value = models.DecimalField(
        _('ارزش فعلی'),
        max_digits=20, decimal_places=0,
        default=0
    )
    ltv_ratio = models.DecimalField(
        _('نسبت LTV'),
        max_digits=5, decimal_places=2,
        default=0.50
    )
    credit_value = models.DecimalField(
        _('ارزش اعتباری'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    is_locked = models.BooleanField(_('قفل شده'), default=True)
    locked_at = models.DateTimeField(_('تاریخ قفل'), null=True, blank=True)

    class Meta:
        verbose_name = _('وثیقه')
        verbose_name_plural = _('وثایق')

    def __str__(self):
        return f"{self.credit_line} - {self.get_collateral_type_display()}"

    def calculate_credit_value(self):
        """Calculate credit value based on LTV"""
        self.credit_value = self.current_value * self.ltv_ratio
        return self


class CreditTransaction(BaseModel):
    """Credit usage transaction"""
    class TransactionType(models.TextChoices):
        DRAW = 'draw', _('برداشت')
        REPAYMENT = 'repayment', _('بازپرداخت')
        INTEREST = 'interest', _('سود')
        FEE = 'fee', _('کارمزد')
        LIQUIDATION = 'liquidation', _('تسویه اجباری')
        ADJUSTMENT = 'adjustment', _('تعدیل')
    
    class TransactionStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        COMPLETED = 'completed', _('تکمیل شده')
        FAILED = 'failed', _('ناموفق')
        REVERSED = 'reversed', _('برگشت خورده')

    credit_line = models.ForeignKey(
        CreditLine,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('خط اعتباری')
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
    balance_before = models.DecimalField(_('مانده قبل'), max_digits=20, decimal_places=0, default=0)
    balance_after = models.DecimalField(_('مانده بعد'), max_digits=20, decimal_places=0, default=0)
    
    reference_number = models.CharField(_('شماره پیگیری'), max_length=100, unique=True)
    description = models.TextField(_('توضیحات'), blank=True)
    
    # For purchases
    merchant_name = models.CharField(_('نام فروشگاه'), max_length=200, blank=True)
    merchant_id = models.CharField(_('شناسه فروشگاه'), max_length=50, blank=True)

    class Meta:
        verbose_name = _('تراکنش اعتباری')
        verbose_name_plural = _('تراکنش‌های اعتباری')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference_number} - {self.get_transaction_type_display()}"


class Loan(BaseModel):
    """Loan (salary-backed or portfolio-backed)"""
    class LoanType(models.TextChoices):
        SALARY_BACKED = 'salary_backed', _('مبتنی بر حقوق')
        PORTFOLIO_BACKED = 'portfolio_backed', _('مبتنی بر پرتفوی')
        WELFARE_BACKED = 'welfare_backed', _('مبتنی بر رفاهیات')
        ORGANIZATIONAL = 'organizational', _('سازمانی')
    
    class LoanStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        APPROVED = 'approved', _('تایید شده')
        DISBURSED = 'disbursed', _('پرداخت شده')
        ACTIVE = 'active', _('فعال')
        COMPLETED = 'completed', _('تکمیل شده')
        DEFAULTED = 'defaulted', _('نکول')
        CANCELLED = 'cancelled', _('لغو شده')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='loans',
        verbose_name=_('کاربر')
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='loans',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    
    loan_type = models.CharField(
        _('نوع وام'),
        max_length=20,
        choices=LoanType.choices
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=LoanStatus.choices,
        default=LoanStatus.PENDING
    )
    
    # Loan Details
    principal_amount = models.DecimalField(
        _('مبلغ اصل'),
        max_digits=20, decimal_places=0
    )
    interest_rate = models.DecimalField(
        _('نرخ سود'),
        max_digits=5, decimal_places=2
    )
    term_months = models.PositiveIntegerField(_('مدت (ماه)'))
    
    # Installment
    monthly_installment = models.DecimalField(
        _('قسط ماهانه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    total_interest = models.DecimalField(
        _('کل سود'),
        max_digits=15, decimal_places=0,
        default=0
    )
    total_payable = models.DecimalField(
        _('کل قابل پرداخت'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Payment Progress
    paid_installments = models.PositiveIntegerField(_('اقساط پرداخت شده'), default=0)
    total_paid = models.DecimalField(
        _('کل پرداخت شده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    remaining_balance = models.DecimalField(
        _('مانده'),
        max_digits=20, decimal_places=0,
        default=0
    )
    
    # Dates
    application_date = models.DateField(_('تاریخ درخواست'), auto_now_add=True)
    approval_date = models.DateField(_('تاریخ تایید'), null=True, blank=True)
    disbursement_date = models.DateField(_('تاریخ پرداخت'), null=True, blank=True)
    first_installment_date = models.DateField(_('تاریخ اولین قسط'), null=True, blank=True)
    maturity_date = models.DateField(_('تاریخ سررسید'), null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_loans',
        verbose_name=_('تایید کننده')
    )
    
    # Deduction from salary
    deduct_from_salary = models.BooleanField(_('کسر از حقوق'), default=True)

    class Meta:
        verbose_name = _('وام')
        verbose_name_plural = _('وام‌ها')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.principal_amount:,}"

    def calculate_loan(self):
        """Calculate loan details"""
        # Simple interest calculation (can be enhanced)
        self.total_interest = (
            self.principal_amount *
            (self.interest_rate / 100) *
            (self.term_months / 12)
        )
        self.total_payable = self.principal_amount + self.total_interest
        self.monthly_installment = self.total_payable / self.term_months
        self.remaining_balance = self.total_payable - self.total_paid
        return self


class LoanInstallment(BaseModel):
    """Loan installment record"""
    class InstallmentStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        PAID = 'paid', _('پرداخت شده')
        OVERDUE = 'overdue', _('معوق')
        PARTIALLY_PAID = 'partially_paid', _('پرداخت جزئی')

    loan = models.ForeignKey(
        Loan,
        on_delete=models.CASCADE,
        related_name='installments',
        verbose_name=_('وام')
    )
    
    installment_number = models.PositiveIntegerField(_('شماره قسط'))
    due_date = models.DateField(_('تاریخ سررسید'))
    
    principal_amount = models.DecimalField(_('اصل'), max_digits=15, decimal_places=0)
    interest_amount = models.DecimalField(_('سود'), max_digits=15, decimal_places=0)
    total_amount = models.DecimalField(_('جمع'), max_digits=15, decimal_places=0)
    
    paid_amount = models.DecimalField(_('مبلغ پرداختی'), max_digits=15, decimal_places=0, default=0)
    paid_date = models.DateField(_('تاریخ پرداخت'), null=True, blank=True)
    
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=InstallmentStatus.choices,
        default=InstallmentStatus.PENDING
    )
    
    late_fee = models.DecimalField(_('جریمه تاخیر'), max_digits=15, decimal_places=0, default=0)
    
    payment_reference = models.CharField(_('شماره پیگیری'), max_length=100, blank=True)

    class Meta:
        verbose_name = _('قسط')
        verbose_name_plural = _('اقساط')
        ordering = ['loan', 'installment_number']
        unique_together = ['loan', 'installment_number']

    def __str__(self):
        return f"{self.loan} - قسط {self.installment_number}"
