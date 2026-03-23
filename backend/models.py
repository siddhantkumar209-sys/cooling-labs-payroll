from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, Enum as SQLEnum, Index
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime, timezone
import uuid
import enum

def generate_uuid():
    return str(uuid.uuid4())

class SubscriptionPlan(str, enum.Enum):
    FREE = "Free"
    BASIC = "Basic"
    PROFESSIONAL = "Professional"
    ENTERPRISE = "Enterprise"

class UserRole(str, enum.Enum):
    ADMIN = "Admin"
    HR = "HR"
    SUPERVISOR = "Supervisor"
    ACCOUNTS = "Accounts"

class EmployeeStatus(str, enum.Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    REJOINED = "Rejoined"

class AttendanceStatus(str, enum.Enum):
    PRESENT = "Present"
    ABSENT = "Absent"
    HALF_DAY = "HalfDay"
    LEAVE = "Leave"
    WO = "WO"
    HOLIDAY = "Holiday"

class PayrollStatus(str, enum.Enum):
    DRAFT = "Draft"
    PENDING_HR = "Pending HR"
    PENDING_ACCOUNTS = "Pending Accounts"
    APPROVED = "Approved"
    LOCKED = "Locked"



class Company(Base):
    __tablename__ = 'companies'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_name = Column(String(255), nullable=False, index=True)
    company_email = Column(String(255), unique=True, nullable=False, index=True)
    plan = Column(SQLEnum(SubscriptionPlan), default=SubscriptionPlan.FREE, nullable=False)
    trial_start_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    trial_end_date = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    max_employees = Column(Integer, default=5)  # Based on plan
    
    # Subscription billing fields
    subscription_status = Column(String(50), default='trial')  # trial, active, expired, cancelled
    razorpay_subscription_id = Column(String(255))
    razorpay_customer_id = Column(String(255))
    current_period_start = Column(DateTime(timezone=True))
    current_period_end = Column(DateTime(timezone=True))
    next_billing_date = Column(DateTime(timezone=True))
    last_payment_date = Column(DateTime(timezone=True))
    last_payment_amount = Column(Float)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    users = relationship('User', back_populates='company')
    employees = relationship('Employee', back_populates='company')
    sites = relationship('Site', back_populates='company')
    trades = relationship('Trade', back_populates='company')

class User(Base):
    __tablename__ = 'users'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    email = Column(String(255), nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    company = relationship('Company', back_populates='users')
    
    __table_args__ = (
        Index('idx_company_email_unique', 'company_id', 'email', unique=True),
    )

class Trade(Base):
    __tablename__ = 'trades'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    company = relationship('Company', back_populates='trades')
    employees = relationship('Employee', back_populates='trade')
    
    __table_args__ = (
        Index('idx_company_trade_unique', 'company_id', 'name', unique=True),
    )

class Site(Base):
    __tablename__ = 'sites'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    name = Column(String(255), nullable=False, index=True)
    location = Column(String(255))
    code = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    company = relationship('Company', back_populates='sites')
    employees = relationship('Employee', back_populates='current_site')
    attendances = relationship('Attendance', back_populates='site')
    
    __table_args__ = (
        Index('idx_company_site_code_unique', 'company_id', 'code', unique=True),
    )

class Employee(Base):
    __tablename__ = 'employees'
    
    emp_id = Column(String(50), primary_key=True)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    name = Column(String(255), nullable=False, index=True)
    trade_id = Column(String(36), ForeignKey('trades.id', ondelete='SET NULL'), index=True)
    mobile = Column(String(20))
    aadhaar = Column(String(12))
    pan = Column(String(10))
    bank_name = Column(String(255))
    bank_account = Column(String(50))
    bank_ifsc = Column(String(11))
    uan = Column(String(12))
    esi_no = Column(String(17))
    current_site_id = Column(String(36), ForeignKey('sites.id', ondelete='SET NULL'), index=True)
    status = Column(SQLEnum(EmployeeStatus), default=EmployeeStatus.ACTIVE, index=True)
    date_of_joining = Column(DateTime(timezone=True))
    date_of_exit = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    company = relationship('Company', back_populates='employees')
    trade = relationship('Trade', back_populates='employees')
    current_site = relationship('Site', back_populates='employees')
    history = relationship('EmployeeHistory', back_populates='employee', cascade='all, delete-orphan')
    attendances = relationship('Attendance', back_populates='employee', cascade='all, delete-orphan')
    ot_advances = relationship('OTAdvance', back_populates='employee', cascade='all, delete-orphan')
    salary_structure = relationship('SalaryStructure', back_populates='employee', uselist=False, cascade='all, delete-orphan')
    payrolls = relationship('Payroll', back_populates='employee', cascade='all, delete-orphan')

class EmployeeHistory(Base):
    __tablename__ = 'employee_history'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    emp_id = Column(String(50), ForeignKey('employees.emp_id', ondelete='CASCADE'), nullable=False, index=True)
    event_type = Column(String(50), nullable=False)
    event_date = Column(DateTime(timezone=True), nullable=False)
    from_site_id = Column(String(36), ForeignKey('sites.id', ondelete='SET NULL'))
    to_site_id = Column(String(36), ForeignKey('sites.id', ondelete='SET NULL'))
    remarks = Column(Text)
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    employee = relationship('Employee', back_populates='history')

class Attendance(Base):
    __tablename__ = 'attendance'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    emp_id = Column(String(50), ForeignKey('employees.emp_id', ondelete='CASCADE'), nullable=False, index=True)
    site_id = Column(String(36), ForeignKey('sites.id', ondelete='CASCADE'), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(SQLEnum(AttendanceStatus), nullable=False)
    in_time = Column(DateTime(timezone=True))
    out_time = Column(DateTime(timezone=True))
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    employee = relationship('Employee', back_populates='attendances')
    site = relationship('Site', back_populates='attendances')
    
    __table_args__ = (
        Index('idx_emp_date_unique', 'emp_id', 'date', unique=True),
    )

class OTAdvance(Base):
    __tablename__ = 'ot_advance'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    emp_id = Column(String(50), ForeignKey('employees.emp_id', ondelete='CASCADE'), nullable=False, index=True)
    site_id = Column(String(36), ForeignKey('sites.id', ondelete='CASCADE'), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    ot_hours = Column(Float, default=0.0)
    advance_amount = Column(Float, default=0.0)
    remarks = Column(Text)
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    employee = relationship('Employee', back_populates='ot_advances')

class SalaryStructure(Base):
    __tablename__ = 'salary_structure'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    emp_id = Column(String(50), ForeignKey('employees.emp_id', ondelete='CASCADE'), unique=True, nullable=False)
    basic = Column(Float, default=0.0)
    vda = Column(Float, default=0.0)
    hra = Column(Float, default=0.0)
    special_allowance = Column(Float, default=0.0)
    telephone_allowance = Column(Float, default=0.0)
    other_allowance = Column(Float, default=0.0)
    conveyance = Column(Float, default=0.0)
    pf_applicable = Column(Boolean, default=True)
    esi_applicable = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    employee = relationship('Employee', back_populates='salary_structure')

class PayrollRule(Base):
    __tablename__ = 'payroll_rules'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    rule_name = Column(String(100), unique=True, nullable=False)
    formula = Column(Text, nullable=False)
    description = Column(Text)
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class Payroll(Base):
    __tablename__ = 'payroll'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    emp_id = Column(String(50), ForeignKey('employees.emp_id', ondelete='CASCADE'), nullable=False, index=True)
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    paid_days = Column(Float, default=0.0)
    basic_earned = Column(Float, default=0.0)
    vda = Column(Float, default=0.0)
    hra = Column(Float, default=0.0)
    special_allowance = Column(Float, default=0.0)
    telephone_allowance = Column(Float, default=0.0)
    other_allowance = Column(Float, default=0.0)
    conveyance = Column(Float, default=0.0)
    ot_hours = Column(Float, default=0.0)
    ot_amount = Column(Float, default=0.0)
    gross_earnings = Column(Float, default=0.0)
    pf_employee = Column(Float, default=0.0)
    pf_employer = Column(Float, default=0.0)
    esi_employee = Column(Float, default=0.0)
    esi_employer = Column(Float, default=0.0)
    lwf = Column(Float, default=0.0)
    advance_deduction = Column(Float, default=0.0)
    other_deduction = Column(Float, default=0.0)
    total_deductions = Column(Float, default=0.0)
    net_pay = Column(Float, default=0.0)
    status = Column(SQLEnum(PayrollStatus), default=PayrollStatus.DRAFT, index=True)
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    employee = relationship('Employee', back_populates='payrolls')
    approvals = relationship('PayrollApproval', back_populates='payroll', cascade='all, delete-orphan')
    
    __table_args__ = (
        Index('idx_emp_month_year_unique', 'emp_id', 'month', 'year', unique=True),
    )

class PayrollApproval(Base):
    __tablename__ = 'payroll_approvals'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    payroll_id = Column(String(36), ForeignKey('payroll.id', ondelete='CASCADE'), nullable=False, index=True)
    approved_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    approval_level = Column(String(50))
    action = Column(String(20))
    remarks = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    payroll = relationship('Payroll', back_populates='approvals')

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    table_name = Column(String(100), nullable=False, index=True)
    record_id = Column(String(100), nullable=False, index=True)
    action = Column(String(20), nullable=False)
    old_values = Column(Text)
    new_values = Column(Text)
    changed_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)