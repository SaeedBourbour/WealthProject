"""
HRM Container Models
Narvest Platform - Porto Architecture
Contains: Employee, Payroll, Leave, Benefits, Attendance models
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from ship.Containers.Core.models import BaseModel, User, Tenant


class EmployeeProfile(BaseModel):
    """
    Extended Employee Profile
    Contains additional employment and financial information
    """
    class ContractType(models.TextChoices):
        PERMANENT = 'permanent', _('رسمی')
        CONTRACT = 'contract', _('قراردادی')
        TEMPORARY = 'temporary', _('موقت')
        PART_TIME = 'part_time', _('پاره‌وقت')
    
    class EmploymentStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        ON_LEAVE = 'on_leave', _('در مرخصی')
        SUSPENDED = 'suspended', _('معلق')
        TERMINATED = 'terminated', _('خاتمه یافته')

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='employee_profile',
        verbose_name=_('کاربر')
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='employees',
        verbose_name=_('سازمان')
    )
    
    # Employment Details
    contract_type = models.CharField(
        _('نوع قرارداد'),
        max_length=20,
        choices=ContractType.choices,
        default=ContractType.PERMANENT
    )
    employment_status = models.CharField(
        _('وضعیت استخدام'),
        max_length=20,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE
    )
    contract_start_date = models.DateField(_('تاریخ شروع قرارداد'), null=True, blank=True)
    contract_end_date = models.DateField(_('تاریخ پایان قرارداد'), null=True, blank=True)
    
    # Organizational
    manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='subordinates',
        verbose_name=_('مدیر مستقیم')
    )
    department_code = models.CharField(_('کد واحد'), max_length=50, blank=True)
    cost_center = models.CharField(_('مرکز هزینه'), max_length=50, blank=True)
    
    # Salary Information
    base_salary = models.DecimalField(
        _('حقوق پایه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    housing_allowance = models.DecimalField(
        _('حق مسکن'),
        max_digits=15, decimal_places=0,
        default=0
    )
    transportation_allowance = models.DecimalField(
        _('حق ایاب و ذهاب'),
        max_digits=15, decimal_places=0,
        default=0
    )
    food_allowance = models.DecimalField(
        _('حق خواربار'),
        max_digits=15, decimal_places=0,
        default=0
    )
    
    # EWA Settings
    ewa_limit_percentage = models.DecimalField(
        _('سقف EWA (درصد)'),
        max_digits=5, decimal_places=2,
        default=50.00,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    ewa_used_this_month = models.DecimalField(
        _('EWA استفاده شده ماه جاری'),
        max_digits=15, decimal_places=0,
        default=0
    )
    
    # Welfare Budget
    annual_welfare_budget = models.DecimalField(
        _('بودجه رفاهیات سالانه'),
        max_digits=15, decimal_places=0,
        default=0
    )
    welfare_used = models.DecimalField(
        _('رفاهیات استفاده شده'),
        max_digits=15, decimal_places=0,
        default=0
    )
    
    # Insurance
    insurance_number = models.CharField(_('شماره بیمه'), max_length=50, blank=True)
    tax_exemption_code = models.CharField(_('کد معافیت مالیاتی'), max_length=50, blank=True)

    class Meta:
        verbose_name = _('پروفایل کارمند')
        verbose_name_plural = _('پروفایل‌های کارمندان')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.tenant.name}"

    @property
    def total_salary(self):
        """Calculate total monthly salary"""
        return (
            self.base_salary +
            self.housing_allowance +
            self.transportation_allowance +
            self.food_allowance
        )

    @property
    def available_ewa(self):
        """Calculate available EWA amount"""
        max_ewa = self.total_salary * (self.ewa_limit_percentage / 100)
        return max_ewa - self.ewa_used_this_month

    @property
    def remaining_welfare(self):
        """Calculate remaining welfare budget"""
        return self.annual_welfare_budget - self.welfare_used


class PayrollPeriod(BaseModel):
    """Payroll period for grouping salary records"""
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='payroll_periods',
        verbose_name=_('سازمان')
    )
    year = models.PositiveIntegerField(_('سال'))
    month = models.PositiveIntegerField(_('ماه'), validators=[MinValueValidator(1), MaxValueValidator(12)])
    start_date = models.DateField(_('تاریخ شروع'))
    end_date = models.DateField(_('تاریخ پایان'))
    is_finalized = models.BooleanField(_('نهایی شده'), default=False)
    finalized_at = models.DateTimeField(_('تاریخ نهایی‌سازی'), null=True, blank=True)
    finalized_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='finalized_payrolls'
    )

    class Meta:
        verbose_name = _('دوره حقوق')
        verbose_name_plural = _('دوره‌های حقوق')
        unique_together = ['tenant', 'year', 'month']
        ordering = ['-year', '-month']

    def __str__(self):
        return f"{self.tenant.name} - {self.year}/{self.month}"


class PayrollRecord(BaseModel):
    """Individual payroll record for each employee"""
    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        APPROVED = 'approved', _('تایید شده')
        PAID = 'paid', _('پرداخت شده')
        CANCELLED = 'cancelled', _('لغو شده')

    period = models.ForeignKey(
        PayrollPeriod,
        on_delete=models.CASCADE,
        related_name='records',
        verbose_name=_('دوره حقوق')
    )
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='payroll_records',
        verbose_name=_('کارمند')
    )
    
    # Earnings
    base_salary = models.DecimalField(_('حقوق پایه'), max_digits=15, decimal_places=0, default=0)
    housing_allowance = models.DecimalField(_('حق مسکن'), max_digits=15, decimal_places=0, default=0)
    transportation_allowance = models.DecimalField(_('حق ایاب و ذهاب'), max_digits=15, decimal_places=0, default=0)
    food_allowance = models.DecimalField(_('حق خواربار'), max_digits=15, decimal_places=0, default=0)
    overtime = models.DecimalField(_('اضافه کاری'), max_digits=15, decimal_places=0, default=0)
    bonus = models.DecimalField(_('پاداش'), max_digits=15, decimal_places=0, default=0)
    commission = models.DecimalField(_('کمیسیون'), max_digits=15, decimal_places=0, default=0)
    other_earnings = models.DecimalField(_('سایر درآمدها'), max_digits=15, decimal_places=0, default=0)
    
    # Deductions
    insurance_deduction = models.DecimalField(_('کسر بیمه'), max_digits=15, decimal_places=0, default=0)
    tax_deduction = models.DecimalField(_('کسر مالیات'), max_digits=15, decimal_places=0, default=0)
    loan_deduction = models.DecimalField(_('کسر وام'), max_digits=15, decimal_places=0, default=0)
    ewa_deduction = models.DecimalField(_('کسر EWA'), max_digits=15, decimal_places=0, default=0)
    other_deductions = models.DecimalField(_('سایر کسورات'), max_digits=15, decimal_places=0, default=0)
    
    # Totals
    gross_salary = models.DecimalField(_('حقوق ناخالص'), max_digits=15, decimal_places=0, default=0)
    total_deductions = models.DecimalField(_('کل کسورات'), max_digits=15, decimal_places=0, default=0)
    net_salary = models.DecimalField(_('حقوق خالص'), max_digits=15, decimal_places=0, default=0)
    
    # Work Days
    work_days = models.PositiveIntegerField(_('روزهای کاری'), default=0)
    absent_days = models.PositiveIntegerField(_('روزهای غیبت'), default=0)
    leave_days = models.PositiveIntegerField(_('روزهای مرخصی'), default=0)
    overtime_hours = models.DecimalField(_('ساعات اضافه کاری'), max_digits=6, decimal_places=2, default=0)
    
    # Status
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    paid_at = models.DateTimeField(_('تاریخ پرداخت'), null=True, blank=True)
    payment_reference = models.CharField(_('شماره پیگیری پرداخت'), max_length=100, blank=True)

    class Meta:
        verbose_name = _('فیش حقوقی')
        verbose_name_plural = _('فیش‌های حقوقی')
        unique_together = ['period', 'employee']
        ordering = ['-period__year', '-period__month']

    def __str__(self):
        return f"{self.employee.user.get_full_name()} - {self.period}"

    def calculate_totals(self):
        """Calculate gross, deductions, and net salary"""
        self.gross_salary = (
            self.base_salary +
            self.housing_allowance +
            self.transportation_allowance +
            self.food_allowance +
            self.overtime +
            self.bonus +
            self.commission +
            self.other_earnings
        )
        self.total_deductions = (
            self.insurance_deduction +
            self.tax_deduction +
            self.loan_deduction +
            self.ewa_deduction +
            self.other_deductions
        )
        self.net_salary = self.gross_salary - self.total_deductions
        return self


class LeaveType(BaseModel):
    """Types of leave available"""
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='leave_types',
        verbose_name=_('سازمان'),
        null=True, blank=True
    )
    name = models.CharField(_('نام نوع مرخصی'), max_length=100)
    name_en = models.CharField(_('نام انگلیسی'), max_length=100, blank=True)
    annual_limit = models.PositiveIntegerField(_('سقف سالانه (روز)'), default=0)
    is_paid = models.BooleanField(_('با حقوق'), default=True)
    requires_approval = models.BooleanField(_('نیاز به تایید'), default=True)
    can_be_hourly = models.BooleanField(_('امکان ساعتی'), default=False)
    
    class Meta:
        verbose_name = _('نوع مرخصی')
        verbose_name_plural = _('انواع مرخصی')

    def __str__(self):
        return self.name


class LeaveRequest(BaseModel):
    """Leave request from employees"""
    class LeaveStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        APPROVED = 'approved', _('تایید شده')
        REJECTED = 'rejected', _('رد شده')
        CANCELLED = 'cancelled', _('لغو شده')

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='leave_requests',
        verbose_name=_('کارمند')
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name='requests',
        verbose_name=_('نوع مرخصی')
    )
    start_date = models.DateField(_('تاریخ شروع'))
    end_date = models.DateField(_('تاریخ پایان'))
    start_time = models.TimeField(_('ساعت شروع'), null=True, blank=True)
    end_time = models.TimeField(_('ساعت پایان'), null=True, blank=True)
    is_hourly = models.BooleanField(_('ساعتی'), default=False)
    reason = models.TextField(_('دلیل'), blank=True)
    
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=LeaveStatus.choices,
        default=LeaveStatus.PENDING
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_leaves',
        verbose_name=_('تایید کننده')
    )
    approved_at = models.DateTimeField(_('تاریخ تایید'), null=True, blank=True)
    rejection_reason = models.TextField(_('دلیل رد'), blank=True)

    class Meta:
        verbose_name = _('درخواست مرخصی')
        verbose_name_plural = _('درخواست‌های مرخصی')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.user.get_full_name()} - {self.leave_type.name}"

    @property
    def duration_days(self):
        """Calculate duration in days"""
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days + 1
        return 0


class Attendance(BaseModel):
    """Daily attendance record"""
    class AttendanceStatus(models.TextChoices):
        PRESENT = 'present', _('حاضر')
        ABSENT = 'absent', _('غایب')
        LATE = 'late', _('تاخیر')
        EARLY_LEAVE = 'early_leave', _('خروج زودتر')
        ON_LEAVE = 'on_leave', _('در مرخصی')
        HOLIDAY = 'holiday', _('تعطیل')

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        verbose_name=_('کارمند')
    )
    date = models.DateField(_('تاریخ'))
    check_in = models.TimeField(_('ساعت ورود'), null=True, blank=True)
    check_out = models.TimeField(_('ساعت خروج'), null=True, blank=True)
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PRESENT
    )
    work_hours = models.DecimalField(
        _('ساعات کاری'),
        max_digits=4, decimal_places=2,
        default=0
    )
    overtime_hours = models.DecimalField(
        _('ساعات اضافه کاری'),
        max_digits=4, decimal_places=2,
        default=0
    )
    notes = models.TextField(_('یادداشت'), blank=True)

    class Meta:
        verbose_name = _('حضور غیاب')
        verbose_name_plural = _('حضور غیاب')
        unique_together = ['employee', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee.user.get_full_name()} - {self.date}"


class Benefit(BaseModel):
    """Employee benefits and welfare"""
    class BenefitType(models.TextChoices):
        WELFARE_CARD = 'welfare_card', _('کارت رفاهیات')
        FOOD_VOUCHER = 'food_voucher', _('بن غذا')
        GIFT_VOUCHER = 'gift_voucher', _('بن هدیه')
        INSURANCE = 'insurance', _('بیمه')
        LOAN = 'loan', _('وام')
        HOUSING = 'housing', _('کمک مسکن')
        TRANSPORTATION = 'transportation', _('ایاب و ذهاب')
        OTHER = 'other', _('سایر')

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='benefits',
        verbose_name=_('کارمند')
    )
    benefit_type = models.CharField(
        _('نوع مزایا'),
        max_length=20,
        choices=BenefitType.choices
    )
    name = models.CharField(_('عنوان'), max_length=200)
    amount = models.DecimalField(_('مبلغ'), max_digits=15, decimal_places=0, default=0)
    assigned_date = models.DateField(_('تاریخ تخصیص'))
    expiry_date = models.DateField(_('تاریخ انقضا'), null=True, blank=True)
    is_converted_to_fund = models.BooleanField(_('تبدیل به صندوق شده'), default=False)
    fund_reference = models.CharField(_('شناسه صندوق'), max_length=100, blank=True)

    class Meta:
        verbose_name = _('مزایا')
        verbose_name_plural = _('مزایا')
        ordering = ['-assigned_date']

    def __str__(self):
        return f"{self.employee.user.get_full_name()} - {self.name}"


class EWARequest(BaseModel):
    """Earned Wage Access (EWA) Request"""
    class EWAStatus(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        APPROVED = 'approved', _('تایید شده')
        PAID = 'paid', _('پرداخت شده')
        REJECTED = 'rejected', _('رد شده')
        CANCELLED = 'cancelled', _('لغو شده')
    
    class EWAType(models.TextChoices):
        ZERO_FEE = 'zero_fee', _('بدون کارمزد')
        WITH_FEE = 'with_fee', _('با کارمزد')

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='ewa_requests',
        verbose_name=_('کارمند')
    )
    amount = models.DecimalField(_('مبلغ درخواستی'), max_digits=15, decimal_places=0)
    fee_amount = models.DecimalField(_('کارمزد'), max_digits=15, decimal_places=0, default=0)
    net_amount = models.DecimalField(_('مبلغ خالص'), max_digits=15, decimal_places=0, default=0)
    
    ewa_type = models.CharField(
        _('نوع EWA'),
        max_length=20,
        choices=EWAType.choices,
        default=EWAType.ZERO_FEE
    )
    status = models.CharField(
        _('وضعیت'),
        max_length=20,
        choices=EWAStatus.choices,
        default=EWAStatus.PENDING
    )
    
    # Approval Flow
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_ewa_requests',
        verbose_name=_('تایید کننده اول')
    )
    second_approver = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='second_approved_ewa_requests',
        verbose_name=_('تایید کننده دوم')
    )
    approved_at = models.DateTimeField(_('تاریخ تایید'), null=True, blank=True)
    rejection_reason = models.TextField(_('دلیل رد'), blank=True)
    
    # Payment
    paid_at = models.DateTimeField(_('تاریخ پرداخت'), null=True, blank=True)
    payment_reference = models.CharField(_('شماره پیگیری'), max_length=100, blank=True)
    
    # Repayment
    repay_in_next_payroll = models.BooleanField(_('بازپرداخت در حقوق بعدی'), default=True)
    repaid_at = models.DateTimeField(_('تاریخ بازپرداخت'), null=True, blank=True)

    class Meta:
        verbose_name = _('درخواست EWA')
        verbose_name_plural = _('درخواست‌های EWA')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.user.get_full_name()} - {self.amount:,}"

    def calculate_fee(self, fee_percentage=1.5):
        """Calculate EWA fee"""
        if self.ewa_type == self.EWAType.WITH_FEE:
            self.fee_amount = self.amount * Decimal(str(fee_percentage / 100))
        else:
            self.fee_amount = 0
        self.net_amount = self.amount - self.fee_amount
        return self
