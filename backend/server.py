from fastapi import FastAPI, APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract, and_, or_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from io import BytesIO
import os
from pathlib import Path
from dotenv import load_dotenv
import json
from openpyxl import Workbook
from openpyxl.styles import Font

from database import get_db, engine
from models import (
    User, UserRole, Employee, EmployeeStatus, Trade, Site,
    EmployeeHistory, Attendance, AttendanceStatus, OTAdvance,
    SalaryStructure, PayrollRule, Payroll, PayrollStatus,
    PayrollApproval, AuditLog, Company, SubscriptionPlan
)
from auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, require_role
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

app = FastAPI(title="Payroll & Labour Management System")
api_router = APIRouter(prefix="/api")

# =============================================================================
# PYDANTIC MODELS
# =============================================================================

# Auth Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: UserRole

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    company_id: str
    company_name: str
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Company Models
class CompanySignup(BaseModel):
    company_name: str
    company_email: EmailStr
    admin_name: str
    admin_email: EmailStr
    admin_password: str

class CompanyResponse(BaseModel):
    id: str
    company_name: str
    company_email: str
    plan: SubscriptionPlan
    is_active: bool
    max_employees: int
    trial_end_date: Optional[datetime]


# Trade Models
class TradeCreate(BaseModel):
    name: str
    description: Optional[str] = None

class TradeResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime

# Site Models
class SiteCreate(BaseModel):
    name: str
    location: Optional[str] = None
    code: Optional[str] = None

class SiteResponse(BaseModel):
    id: str
    name: str
    location: Optional[str]
    code: Optional[str]
    is_active: bool
    created_at: datetime

# Employee Models
class EmployeeCreate(BaseModel):
    emp_id: str
    name: str
    trade_id: Optional[str] = None
    mobile: Optional[str] = None
    aadhaar: Optional[str] = None
    pan: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    bank_ifsc: Optional[str] = None
    uan: Optional[str] = None
    esi_no: Optional[str] = None
    current_site_id: Optional[str] = None
    status: EmployeeStatus = EmployeeStatus.ACTIVE
    date_of_joining: Optional[datetime] = None

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    trade_id: Optional[str] = None
    mobile: Optional[str] = None
    aadhaar: Optional[str] = None
    pan: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    bank_ifsc: Optional[str] = None
    uan: Optional[str] = None
    esi_no: Optional[str] = None
    current_site_id: Optional[str] = None
    status: Optional[EmployeeStatus] = None

class EmployeeResponse(BaseModel):
    emp_id: str
    name: str
    trade_id: Optional[str]
    trade_name: Optional[str] = None
    mobile: Optional[str]
    aadhaar: Optional[str]
    pan: Optional[str]
    bank_name: Optional[str]
    bank_account: Optional[str]
    bank_ifsc: Optional[str]
    uan: Optional[str]
    esi_no: Optional[str]
    current_site_id: Optional[str]
    current_site_name: Optional[str] = None
    status: EmployeeStatus
    date_of_joining: Optional[datetime]
    date_of_exit: Optional[datetime]
    created_at: datetime
    updated_at: datetime

# Attendance Models
class AttendanceCreate(BaseModel):
    emp_id: str
    site_id: str
    date: datetime
    status: AttendanceStatus
    in_time: Optional[datetime] = None
    out_time: Optional[datetime] = None

class BulkAttendanceCreate(BaseModel):
    site_id: str
    date: datetime
    entries: List[dict]

class AttendanceResponse(BaseModel):
    id: str
    emp_id: str
    employee_name: Optional[str] = None
    site_id: str
    site_name: Optional[str] = None
    date: datetime
    status: AttendanceStatus
    in_time: Optional[datetime]
    out_time: Optional[datetime]
    created_at: datetime

class MonthlyAttendanceSummary(BaseModel):
    emp_id: str
    employee_name: str
    total_present: int
    total_half_day: int
    total_leave: int
    total_absent: int
    total_wo: int
    total_holiday: int
    paid_days: float

# OT & Advance Models
class OTAdvanceCreate(BaseModel):
    emp_id: str
    site_id: str
    date: datetime
    ot_hours: float = 0.0
    advance_amount: float = 0.0
    remarks: Optional[str] = None

class OTAdvanceResponse(BaseModel):
    id: str
    emp_id: str
    employee_name: Optional[str] = None
    site_id: str
    date: datetime
    ot_hours: float
    advance_amount: float
    remarks: Optional[str]
    created_at: datetime

# Salary Structure Models
class SalaryStructureCreate(BaseModel):
    emp_id: str
    basic: float = 0.0
    vda: float = 0.0
    hra: float = 0.0
    special_allowance: float = 0.0
    telephone_allowance: float = 0.0
    other_allowance: float = 0.0
    conveyance: float = 0.0
    pf_applicable: bool = True
    esi_applicable: bool = True

class SalaryStructureResponse(BaseModel):
    id: str
    emp_id: str
    basic: float
    vda: float
    hra: float
    special_allowance: float
    telephone_allowance: float
    other_allowance: float
    conveyance: float
    pf_applicable: bool
    esi_applicable: bool
    created_at: datetime
    updated_at: datetime

# Payroll Models
class PayrollCreate(BaseModel):
    month: int
    year: int
    employee_ids: Optional[List[str]] = None

class PayrollResponse(BaseModel):
    id: str
    emp_id: str
    employee_name: Optional[str] = None
    month: int
    year: int
    paid_days: float
    basic_earned: float
    vda: float
    hra: float
    special_allowance: float
    telephone_allowance: float
    other_allowance: float
    conveyance: float
    ot_hours: float
    ot_amount: float
    gross_earnings: float
    pf_employee: float
    pf_employer: float
    esi_employee: float
    esi_employer: float
    lwf: float
    advance_deduction: float
    other_deduction: float
    total_deductions: float
    net_pay: float
    status: PayrollStatus
    created_at: datetime

class PayrollApprovalCreate(BaseModel):
    payroll_ids: List[str]
    action: str
    remarks: Optional[str] = None

# Dashboard Models
class DashboardStats(BaseModel):
    total_active_employees: int
    total_sites: int
    pending_attendance_count: int
    pending_payroll_count: int
    current_month_payroll_cost: float
    site_wise_count: List[dict]

# =============================================================================


# =============================================================================
# MULTI-TENANT HELPER FUNCTIONS
# =============================================================================

async def check_employee_limit(company_id: str, db: AsyncSession) -> bool:
    """Check if company has reached max employee limit"""
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    
    if not company:
        return False
    
    # Count active employees
    count_result = await db.execute(
        select(func.count(Employee.emp_id)).where(
            Employee.company_id == company_id,
            Employee.status == EmployeeStatus.ACTIVE
        )
    )
    current_count = count_result.scalar() or 0
    
    return current_count < company.max_employees

async def check_subscription_active(company_id: str, db: AsyncSession) -> bool:
    """Check if company subscription is active"""
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    
    if not company or not company.is_active:
        return False
    
    # Check trial expiry for free plan
    if company.plan == SubscriptionPlan.FREE and company.trial_end_date:
        return datetime.now(timezone.utc) <= company.trial_end_date
    
    return True

# AUTH ENDPOINTS
# =============================================================================


@api_router.post("/auth/signup", response_model=TokenResponse)
async def company_signup(signup_data: CompanySignup, db: AsyncSession = Depends(get_db)):
    """Create new company with admin user (SaaS signup)"""
    # Check if company email already exists
    result = await db.execute(select(Company).where(Company.company_email == signup_data.company_email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Company email already registered")
    
    # Create company with 7-day trial
    trial_end = datetime.now(timezone.utc) + timedelta(days=7)
    company = Company(
        company_name=signup_data.company_name,
        company_email=signup_data.company_email,
        plan=SubscriptionPlan.FREE,
        trial_start_date=datetime.now(timezone.utc),
        trial_end_date=trial_end,
        is_active=True,
        max_employees=5  # Free plan limit
    )
    db.add(company)
    await db.flush()
    
    # Check if admin email already exists in this company
    result = await db.execute(select(User).where(
        User.company_id == company.id,
        User.email == signup_data.admin_email
    ))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Admin email already exists in this company")
    
    # Create admin user
    admin_user = User(
        company_id=company.id,
        email=signup_data.admin_email,
        password_hash=get_password_hash(signup_data.admin_password),
        full_name=signup_data.admin_name,
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(admin_user)
    
    # Create default trades for the company
    default_trades = ["Fitter", "Welder", "Helper", "Technician", "Supervisor", "Electrician", "Plumber", "Rigger"]
    for trade_name in default_trades:
        trade = Trade(
            company_id=company.id,
            name=trade_name,
            description=f"{trade_name} role"
        )
        db.add(trade)
    
    await db.commit()
    await db.refresh(admin_user)
    await db.refresh(company)
    
    # Generate token with company_id
    access_token = create_access_token(data={"sub": admin_user.id, "company_id": company.id})
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=admin_user.id,
            email=admin_user.email,
            full_name=admin_user.full_name,
            role=admin_user.role,
            is_active=admin_user.is_active,
            company_id=company.id,
            company_name=company.company_name,
            created_at=admin_user.created_at
        )
    )


@api_router.post("/auth/register", response_model=UserResponse)
async def register_user(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        role=user_data.role
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).options(selectinload(User.company)).where(User.email == credentials.email)
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="User account is inactive")
    
    if not user.company.is_active:
        raise HTTPException(status_code=400, detail="Company account is inactive")
    
    # Check if trial has expired for free plan
    if user.company.plan == SubscriptionPlan.FREE and user.company.trial_end_date:
        if datetime.now(timezone.utc) > user.company.trial_end_date:
            raise HTTPException(status_code=403, detail="Trial period has expired. Please upgrade your plan.")
    
    access_token = create_access_token(data={"sub": user.id, "company_id": user.company_id})
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active,
            company_id=user.company_id,
            company_name=user.company.company_name,
            created_at=user.created_at
        )
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch company info
    result = await db.execute(select(Company).where(Company.id == current_user.company_id))
    company = result.scalar_one_or_none()
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        company_id=current_user.company_id,
        company_name=company.company_name if company else "",
        created_at=current_user.created_at
    )

# =============================================================================
# TRADE ENDPOINTS
# =============================================================================

@api_router.post("/trades", response_model=TradeResponse)
async def create_trade(
    trade_data: TradeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.HR))
):
    # Check for duplicate
    result = await db.execute(select(Trade).where(
        Trade.company_id == current_user.company_id,
        Trade.name == trade_data.name
    ))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Trade name already exists")
    
    trade = Trade(company_id=current_user.company_id, **trade_data.model_dump())
    db.add(trade)
    await db.commit()
    await db.refresh(trade)
    
    return TradeResponse(
        id=trade.id,
        name=trade.name,
        description=trade.description,
        is_active=trade.is_active,
        created_at=trade.created_at
    )

@api_router.get("/trades", response_model=List[TradeResponse])
async def get_all_trades(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Trade).where(
        Trade.company_id == current_user.company_id,
        Trade.is_active.is_(True)
    ).order_by(Trade.name))
    trades = result.scalars().all()
    
    return [TradeResponse(
        id=trade.id,
        name=trade.name,
        description=trade.description,
        is_active=trade.is_active,
        created_at=trade.created_at
    ) for trade in trades]

# =============================================================================
# SITE ENDPOINTS
# =============================================================================

@api_router.post("/sites", response_model=SiteResponse)
async def create_site(
    site_data: SiteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.HR))
):
    site = Site(company_id=current_user.company_id, **site_data.model_dump())
    db.add(site)
    await db.commit()
    await db.refresh(site)
    
    return SiteResponse(
        id=site.id,
        name=site.name,
        location=site.location,
        code=site.code,
        is_active=site.is_active,
        created_at=site.created_at
    )

@api_router.get("/sites", response_model=List[SiteResponse])
async def get_all_sites(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Site).where(
        Site.company_id == current_user.company_id,
        Site.is_active.is_(True)
    ).order_by(Site.name))
    sites = result.scalars().all()
    
    return [SiteResponse(
        id=site.id,
        name=site.name,
        location=site.location,
        code=site.code,
        is_active=site.is_active,
        created_at=site.created_at
    ) for site in sites]

# =============================================================================
# EMPLOYEE ENDPOINTS
# =============================================================================

@api_router.post("/employees", response_model=EmployeeResponse)
async def create_employee(
    employee_data: EmployeeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.HR))
):
    # Check for duplicate emp_id
    result = await db.execute(select(Employee).where(
        Employee.company_id == current_user.company_id,
        Employee.emp_id == employee_data.emp_id
    ))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Employee ID already exists")

    if employee_data.trade_id:
        trade_result = await db.execute(select(Trade).where(
            Trade.company_id == current_user.company_id,
            Trade.id == employee_data.trade_id,
            Trade.is_active.is_(True)
        ))
        if not trade_result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Trade not found")

    if employee_data.current_site_id:
        site_result = await db.execute(select(Site).where(
            Site.company_id == current_user.company_id,
            Site.id == employee_data.current_site_id,
            Site.is_active.is_(True)
        ))
        if not site_result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Site not found")
    
    employee = Employee(company_id=current_user.company_id, **employee_data.model_dump())
    db.add(employee)
    
    # Create history entry
    history = EmployeeHistory(
        emp_id=employee.emp_id,
        event_type="Join",
        event_date=employee_data.date_of_joining or datetime.now(timezone.utc),
        to_site_id=employee_data.current_site_id,
        created_by=current_user.id
    )
    db.add(history)
    
    await db.commit()
    await db.refresh(employee)
    
    # Fetch related data
    trade_name = None
    site_name = None
    if employee.trade_id:
        trade_result = await db.execute(select(Trade).where(
            Trade.company_id == current_user.company_id,
            Trade.id == employee.trade_id
        ))
        trade = trade_result.scalar_one_or_none()
        trade_name = trade.name if trade else None
    
    if employee.current_site_id:
        site_result = await db.execute(select(Site).where(
            Site.company_id == current_user.company_id,
            Site.id == employee.current_site_id
        ))
        site = site_result.scalar_one_or_none()
        site_name = site.name if site else None
    
    return EmployeeResponse(
        emp_id=employee.emp_id,
        name=employee.name,
        trade_id=employee.trade_id,
        trade_name=trade_name,
        mobile=employee.mobile,
        aadhaar=employee.aadhaar,
        pan=employee.pan,
        bank_name=employee.bank_name,
        bank_account=employee.bank_account,
        bank_ifsc=employee.bank_ifsc,
        uan=employee.uan,
        esi_no=employee.esi_no,
        current_site_id=employee.current_site_id,
        current_site_name=site_name,
        status=employee.status,
        date_of_joining=employee.date_of_joining,
        date_of_exit=employee.date_of_exit,
        created_at=employee.created_at,
        updated_at=employee.updated_at
    )

@api_router.get("/employees", response_model=List[EmployeeResponse])
async def get_all_employees(
    status: Optional[str] = None,
    site_id: Optional[str] = None,
    trade_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Employee).options(
        selectinload(Employee.trade),
        selectinload(Employee.current_site)
    ).where(Employee.company_id == current_user.company_id)
    
    filters = []
    if status:
        filters.append(Employee.status == status)
    if site_id:
        filters.append(Employee.current_site_id == site_id)
    if trade_id:
        filters.append(Employee.trade_id == trade_id)
    
    if filters:
        query = query.where(and_(*filters))
    
    query = query.order_by(Employee.name)
    result = await db.execute(query)
    employees = result.scalars().all()
    
    return [EmployeeResponse(
        emp_id=emp.emp_id,
        name=emp.name,
        trade_id=emp.trade_id,
        trade_name=emp.trade.name if emp.trade else None,
        mobile=emp.mobile,
        aadhaar=emp.aadhaar,
        pan=emp.pan,
        bank_name=emp.bank_name,
        bank_account=emp.bank_account,
        bank_ifsc=emp.bank_ifsc,
        uan=emp.uan,
        esi_no=emp.esi_no,
        current_site_id=emp.current_site_id,
        current_site_name=emp.current_site.name if emp.current_site else None,
        status=emp.status,
        date_of_joining=emp.date_of_joining,
        date_of_exit=emp.date_of_exit,
        created_at=emp.created_at,
        updated_at=emp.updated_at
    ) for emp in employees]

@api_router.get("/employees/{emp_id}", response_model=EmployeeResponse)
async def get_employee(
    emp_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Employee)
        .options(selectinload(Employee.trade), selectinload(Employee.current_site))
        .where(
            Employee.company_id == current_user.company_id,
            Employee.emp_id == emp_id
        )
    )
    employee = result.scalar_one_or_none()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    return EmployeeResponse(
        emp_id=employee.emp_id,
        name=employee.name,
        trade_id=employee.trade_id,
        trade_name=employee.trade.name if employee.trade else None,
        mobile=employee.mobile,
        aadhaar=employee.aadhaar,
        pan=employee.pan,
        bank_name=employee.bank_name,
        bank_account=employee.bank_account,
        bank_ifsc=employee.bank_ifsc,
        uan=employee.uan,
        esi_no=employee.esi_no,
        current_site_id=employee.current_site_id,
        current_site_name=employee.current_site.name if employee.current_site else None,
        status=employee.status,
        date_of_joining=employee.date_of_joining,
        date_of_exit=employee.date_of_exit,
        created_at=employee.created_at,
        updated_at=employee.updated_at
    )

@api_router.put("/employees/{emp_id}", response_model=EmployeeResponse)
async def update_employee(
    emp_id: str,
    employee_data: EmployeeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.HR))
):
    result = await db.execute(select(Employee).where(
        Employee.company_id == current_user.company_id,
        Employee.emp_id == emp_id
    ))
    employee = result.scalar_one_or_none()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if employee_data.trade_id:
        trade_result = await db.execute(select(Trade).where(
            Trade.company_id == current_user.company_id,
            Trade.id == employee_data.trade_id,
            Trade.is_active.is_(True)
        ))
        if not trade_result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Trade not found")

    if employee_data.current_site_id:
        site_result = await db.execute(select(Site).where(
            Site.company_id == current_user.company_id,
            Site.id == employee_data.current_site_id,
            Site.is_active.is_(True)
        ))
        if not site_result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Site not found")
    
    # Track site transfer
    old_site_id = employee.current_site_id
    
    for key, value in employee_data.model_dump(exclude_unset=True).items():
        setattr(employee, key, value)
    
    # If site changed, create history
    if employee_data.current_site_id and old_site_id != employee_data.current_site_id:
        history = EmployeeHistory(
            emp_id=emp_id,
            event_type="Site Transfer",
            event_date=datetime.now(timezone.utc),
            from_site_id=old_site_id,
            to_site_id=employee_data.current_site_id,
            created_by=current_user.id
        )
        db.add(history)
    
    await db.commit()
    await db.refresh(employee)
    
    # Fetch related data
    trade_name = None
    site_name = None
    if employee.trade_id:
        trade_result = await db.execute(select(Trade).where(
            Trade.company_id == current_user.company_id,
            Trade.id == employee.trade_id
        ))
        trade = trade_result.scalar_one_or_none()
        trade_name = trade.name if trade else None
    
    if employee.current_site_id:
        site_result = await db.execute(select(Site).where(
            Site.company_id == current_user.company_id,
            Site.id == employee.current_site_id
        ))
        site = site_result.scalar_one_or_none()
        site_name = site.name if site else None
    
    return EmployeeResponse(
        emp_id=employee.emp_id,
        name=employee.name,
        trade_id=employee.trade_id,
        trade_name=trade_name,
        mobile=employee.mobile,
        aadhaar=employee.aadhaar,
        pan=employee.pan,
        bank_name=employee.bank_name,
        bank_account=employee.bank_account,
        bank_ifsc=employee.bank_ifsc,
        uan=employee.uan,
        esi_no=employee.esi_no,
        current_site_id=employee.current_site_id,
        current_site_name=site_name,
        status=employee.status,
        date_of_joining=employee.date_of_joining,
        date_of_exit=employee.date_of_exit,
        created_at=employee.created_at,
        updated_at=employee.updated_at
    )

# =============================================================================
# ATTENDANCE ENDPOINTS
# =============================================================================

@api_router.post("/attendance", response_model=AttendanceResponse)
async def create_attendance(
    attendance_data: AttendanceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.SUPERVISOR, UserRole.HR, UserRole.ADMIN))
):
    employee_result = await db.execute(select(Employee).where(
        Employee.company_id == current_user.company_id,
        Employee.emp_id == attendance_data.emp_id
    ))
    employee = employee_result.scalar_one_or_none()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    site_result = await db.execute(select(Site).where(
        Site.company_id == current_user.company_id,
        Site.id == attendance_data.site_id
    ))
    site = site_result.scalar_one_or_none()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    # Check for duplicate
    result = await db.execute(
        select(Attendance).where(
            and_(
                Attendance.emp_id == attendance_data.emp_id,
                func.date(Attendance.date) == attendance_data.date.date()
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Attendance already exists for this employee on this date")
    
    attendance = Attendance(**attendance_data.model_dump(), created_by=current_user.id)
    db.add(attendance)
    await db.commit()
    await db.refresh(attendance)
    
    return AttendanceResponse(
        id=attendance.id,
        emp_id=attendance.emp_id,
        employee_name=employee.name if employee else None,
        site_id=attendance.site_id,
        site_name=site.name if site else None,
        date=attendance.date,
        status=attendance.status,
        in_time=attendance.in_time,
        out_time=attendance.out_time,
        created_at=attendance.created_at
    )

@api_router.post("/attendance/bulk", response_model=dict)
async def create_bulk_attendance(
    bulk_data: BulkAttendanceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.SUPERVISOR, UserRole.HR, UserRole.ADMIN))
):
    success_count = 0
    error_count = 0
    errors = []

    site_result = await db.execute(select(Site).where(
        Site.company_id == current_user.company_id,
        Site.id == bulk_data.site_id,
        Site.is_active.is_(True)
    ))
    if not site_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Site not found")
    
    for entry in bulk_data.entries:
        try:
            emp_id = entry.get("emp_id")
            status_value = entry.get("status")
            in_time = entry.get("in_time")
            out_time = entry.get("out_time")

            employee_result = await db.execute(select(Employee).where(
                Employee.company_id == current_user.company_id,
                Employee.emp_id == emp_id
            ))
            if not employee_result.scalar_one_or_none():
                error_count += 1
                errors.append(f"Employee not found for {emp_id}")
                continue
            
            # Check for duplicate
            result = await db.execute(
                select(Attendance).where(
                    and_(
                        Attendance.emp_id == emp_id,
                        func.date(Attendance.date) == bulk_data.date.date()
                    )
                )
            )
            if result.scalar_one_or_none():
                error_count += 1
                errors.append(f"Attendance already exists for {emp_id}")
                continue
            
            attendance = Attendance(
                emp_id=emp_id,
                site_id=bulk_data.site_id,
                date=bulk_data.date,
                status=AttendanceStatus(status_value),
                in_time=in_time,
                out_time=out_time,
                created_by=current_user.id
            )
            db.add(attendance)
            success_count += 1
        except Exception as e:
            error_count += 1
            errors.append(f"Error for {entry.get('emp_id', 'unknown')}: {str(e)}")
    
    await db.commit()
    
    return {
        "success_count": success_count,
        "error_count": error_count,
        "errors": errors
    }

@api_router.get("/attendance", response_model=List[AttendanceResponse])
async def get_attendance(
    site_id: Optional[str] = None,
    emp_id: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Attendance).join(
        Employee, Attendance.emp_id == Employee.emp_id
    ).options(
        selectinload(Attendance.employee),
        selectinload(Attendance.site)
    ).where(Employee.company_id == current_user.company_id)
    
    filters = []
    if site_id:
        filters.append(Attendance.site_id == site_id)
    if emp_id:
        filters.append(Attendance.emp_id == emp_id)
    if from_date:
        filters.append(Attendance.date >= from_date)
    if to_date:
        filters.append(Attendance.date <= to_date)
    
    if filters:
        query = query.where(and_(*filters))
    
    query = query.order_by(Attendance.date.desc())
    result = await db.execute(query)
    attendances = result.scalars().all()
    
    return [AttendanceResponse(
        id=att.id,
        emp_id=att.emp_id,
        employee_name=att.employee.name if att.employee else None,
        site_id=att.site_id,
        site_name=att.site.name if att.site else None,
        date=att.date,
        status=att.status,
        in_time=att.in_time,
        out_time=att.out_time,
        created_at=att.created_at
    ) for att in attendances]


@api_router.get("/attendance/monthly-summary", response_model=List[MonthlyAttendanceSummary])
async def get_monthly_attendance_summary(
    month: int,
    year: int,
    site_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get monthly attendance summary for all employees"""
    from_date = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        to_date = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        to_date = datetime(year, month + 1, 1, tzinfo=timezone.utc)
    
    # Get all employees
    emp_query = select(Employee).where(
        Employee.company_id == current_user.company_id,
        Employee.status == EmployeeStatus.ACTIVE
    )
    if site_id:
        emp_query = emp_query.where(Employee.current_site_id == site_id)
    
    emp_result = await db.execute(emp_query)
    employees = emp_result.scalars().all()
    
    summaries = []
    
    for employee in employees:
        # Get attendance for this employee
        att_result = await db.execute(
            select(Attendance).where(
                and_(
                    Attendance.emp_id == employee.emp_id,
                    Attendance.date >= from_date,
                    Attendance.date < to_date
                )
            )
        )
        attendances = att_result.scalars().all()
        
        # Count by status
        total_present = sum(1 for a in attendances if a.status == AttendanceStatus.PRESENT)
        total_half_day = sum(1 for a in attendances if a.status == AttendanceStatus.HALF_DAY)
        total_leave = sum(1 for a in attendances if a.status == AttendanceStatus.LEAVE)
        total_absent = sum(1 for a in attendances if a.status == AttendanceStatus.ABSENT)
        total_wo = sum(1 for a in attendances if a.status == AttendanceStatus.WO)
        total_holiday = sum(1 for a in attendances if a.status == AttendanceStatus.HOLIDAY)
        
        # Calculate paid days
        paid_days = total_present + (total_half_day * 0.5) + total_leave
        
        summaries.append(MonthlyAttendanceSummary(
            emp_id=employee.emp_id,
            employee_name=employee.name,
            total_present=total_present,
            total_half_day=total_half_day,
            total_leave=total_leave,
            total_absent=total_absent,
            total_wo=total_wo,
            total_holiday=total_holiday,
            paid_days=paid_days
        ))
    
    return summaries

# =============================================================================
# OT & ADVANCE ENDPOINTS
# =============================================================================

@api_router.post("/ot-advance", response_model=OTAdvanceResponse)
async def create_ot_advance(
    data: OTAdvanceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.SUPERVISOR, UserRole.HR, UserRole.ADMIN))
):
    employee_result = await db.execute(select(Employee).where(
        Employee.company_id == current_user.company_id,
        Employee.emp_id == data.emp_id
    ))
    if not employee_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Employee not found")

    site_result = await db.execute(select(Site).where(
        Site.company_id == current_user.company_id,
        Site.id == data.site_id
    ))
    if not site_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Site not found")

    ot_advance = OTAdvance(**data.model_dump(), created_by=current_user.id)
    db.add(ot_advance)
    await db.commit()
    await db.refresh(ot_advance)
    
    # Fetch employee name
    emp_result = await db.execute(select(Employee).where(Employee.emp_id == ot_advance.emp_id))
    employee = emp_result.scalar_one_or_none()
    
    return OTAdvanceResponse(
        id=ot_advance.id,
        emp_id=ot_advance.emp_id,
        employee_name=employee.name if employee else None,
        site_id=ot_advance.site_id,
        date=ot_advance.date,
        ot_hours=ot_advance.ot_hours,
        advance_amount=ot_advance.advance_amount,
        remarks=ot_advance.remarks,
        created_at=ot_advance.created_at
    )

@api_router.get("/ot-advance", response_model=List[OTAdvanceResponse])
async def get_ot_advance(
    emp_id: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(OTAdvance).join(
        Employee, OTAdvance.emp_id == Employee.emp_id
    ).options(selectinload(OTAdvance.employee)).where(Employee.company_id == current_user.company_id)
    
    filters = []
    if emp_id:
        filters.append(OTAdvance.emp_id == emp_id)
    if from_date:
        filters.append(OTAdvance.date >= from_date)
    if to_date:
        filters.append(OTAdvance.date <= to_date)
    
    if filters:
        query = query.where(and_(*filters))
    
    query = query.order_by(OTAdvance.date.desc())
    result = await db.execute(query)
    ot_advances = result.scalars().all()
    
    return [OTAdvanceResponse(
        id=ota.id,
        emp_id=ota.emp_id,
        employee_name=ota.employee.name if ota.employee else None,
        site_id=ota.site_id,
        date=ota.date,
        ot_hours=ota.ot_hours,
        advance_amount=ota.advance_amount,
        remarks=ota.remarks,
        created_at=ota.created_at
    ) for ota in ot_advances]

# =============================================================================
# SALARY STRUCTURE ENDPOINTS
# =============================================================================

@api_router.post("/salary-structure", response_model=SalaryStructureResponse)
async def create_salary_structure(
    data: SalaryStructureCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.HR, UserRole.ADMIN))
):
    employee_result = await db.execute(select(Employee).where(
        Employee.company_id == current_user.company_id,
        Employee.emp_id == data.emp_id
    ))
    if not employee_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Employee not found")

    # Check if already exists
    result = await db.execute(
        select(SalaryStructure)
        .join(Employee, SalaryStructure.emp_id == Employee.emp_id)
        .where(
            Employee.company_id == current_user.company_id,
            SalaryStructure.emp_id == data.emp_id
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Salary structure already exists for this employee")
    
    salary_structure = SalaryStructure(**data.model_dump())
    db.add(salary_structure)
    await db.commit()
    await db.refresh(salary_structure)
    
    return SalaryStructureResponse(
        id=salary_structure.id,
        emp_id=salary_structure.emp_id,
        basic=salary_structure.basic,
        vda=salary_structure.vda,
        hra=salary_structure.hra,
        special_allowance=salary_structure.special_allowance,
        telephone_allowance=salary_structure.telephone_allowance,
        other_allowance=salary_structure.other_allowance,
        conveyance=salary_structure.conveyance,
        pf_applicable=salary_structure.pf_applicable,
        esi_applicable=salary_structure.esi_applicable,
        created_at=salary_structure.created_at,
        updated_at=salary_structure.updated_at
    )

@api_router.get("/salary-structure/{emp_id}", response_model=SalaryStructureResponse)
async def get_salary_structure(
    emp_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(SalaryStructure)
        .join(Employee, SalaryStructure.emp_id == Employee.emp_id)
        .where(
            Employee.company_id == current_user.company_id,
            SalaryStructure.emp_id == emp_id
        )
    )
    salary_structure = result.scalar_one_or_none()
    
    if not salary_structure:
        raise HTTPException(status_code=404, detail="Salary structure not found")
    
    return SalaryStructureResponse(
        id=salary_structure.id,
        emp_id=salary_structure.emp_id,
        basic=salary_structure.basic,
        vda=salary_structure.vda,
        hra=salary_structure.hra,
        special_allowance=salary_structure.special_allowance,
        telephone_allowance=salary_structure.telephone_allowance,
        other_allowance=salary_structure.other_allowance,
        conveyance=salary_structure.conveyance,
        pf_applicable=salary_structure.pf_applicable,
        esi_applicable=salary_structure.esi_applicable,
        created_at=salary_structure.created_at,
        updated_at=salary_structure.updated_at
    )

@api_router.put("/salary-structure/{emp_id}", response_model=SalaryStructureResponse)
async def update_salary_structure(
    emp_id: str,
    data: SalaryStructureCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.HR, UserRole.ADMIN))
):
    result = await db.execute(
        select(SalaryStructure)
        .join(Employee, SalaryStructure.emp_id == Employee.emp_id)
        .where(
            Employee.company_id == current_user.company_id,
            SalaryStructure.emp_id == emp_id
        )
    )
    salary_structure = result.scalar_one_or_none()
    
    if not salary_structure:
        raise HTTPException(status_code=404, detail="Salary structure not found")
    
    for key, value in data.model_dump(exclude={'emp_id'}).items():
        setattr(salary_structure, key, value)
    
    await db.commit()
    await db.refresh(salary_structure)
    
    return SalaryStructureResponse(
        id=salary_structure.id,
        emp_id=salary_structure.emp_id,
        basic=salary_structure.basic,
        vda=salary_structure.vda,
        hra=salary_structure.hra,
        special_allowance=salary_structure.special_allowance,
        telephone_allowance=salary_structure.telephone_allowance,
        other_allowance=salary_structure.other_allowance,
        conveyance=salary_structure.conveyance,
        pf_applicable=salary_structure.pf_applicable,
        esi_applicable=salary_structure.esi_applicable,
        created_at=salary_structure.created_at,
        updated_at=salary_structure.updated_at
    )

# =============================================================================
# PAYROLL ENDPOINTS
# =============================================================================

def calculate_payroll(salary: SalaryStructure, paid_days: float, ot_hours: float, advance: float):
    """Calculate payroll based on rules with proper PF/ESI applicability checks"""
    # Calculate earnings prorated by paid days
    basic_earned = (salary.basic / 30) * paid_days
    vda = (salary.vda / 30) * paid_days
    hra = (salary.hra / 30) * paid_days
    special_allowance = (salary.special_allowance / 30) * paid_days
    telephone_allowance = (salary.telephone_allowance / 30) * paid_days
    other_allowance = (salary.other_allowance / 30) * paid_days
    conveyance = (salary.conveyance / 30) * paid_days
    
    # OT calculation (1.5x of basic hourly rate)
    hourly_rate = salary.basic / 30 / 8
    ot_amount = ot_hours * hourly_rate * 1.5
    
    # Gross earnings
    gross_earnings = (basic_earned + vda + hra + special_allowance + 
                     telephone_allowance + other_allowance + conveyance + ot_amount)
    
    # Calculate deductions based on applicability flags
    pf_employee = 0.0
    pf_employer = 0.0
    if salary.pf_applicable:
        # PF: 12% on min(basic, 15000)
        pf_base = min(salary.basic, 15000)
        pf_employee = pf_base * 0.12
        pf_employer = pf_base * 0.12
    
    esi_employee = 0.0
    esi_employer = 0.0
    if salary.esi_applicable and gross_earnings <= 21000:
        # ESI: 0.75% employee, 3.25% employer if gross <= 21000
        esi_employee = gross_earnings * 0.0075
        esi_employer = gross_earnings * 0.0325
    
    # LWF (Haryana): Fixed amount
    lwf = 20.0 if gross_earnings > 0 else 0.0
    
    # Total deductions
    total_deductions = pf_employee + esi_employee + lwf + advance
    
    # Net pay
    net_pay = gross_earnings - total_deductions
    
    return {
        "paid_days": paid_days,
        "basic_earned": round(basic_earned, 2),
        "vda": round(vda, 2),
        "hra": round(hra, 2),
        "special_allowance": round(special_allowance, 2),
        "telephone_allowance": round(telephone_allowance, 2),
        "other_allowance": round(other_allowance, 2),
        "conveyance": round(conveyance, 2),
        "ot_hours": ot_hours,
        "ot_amount": round(ot_amount, 2),
        "gross_earnings": round(gross_earnings, 2),
        "pf_employee": round(pf_employee, 2),
        "pf_employer": round(pf_employer, 2),
        "esi_employee": round(esi_employee, 2),
        "esi_employer": round(esi_employer, 2),
        "lwf": round(lwf, 2),
        "advance_deduction": round(advance, 2),
        "other_deduction": 0.0,
        "total_deductions": round(total_deductions, 2),
        "net_pay": round(net_pay, 2)
    }


def build_excel_file(sheet_name: str, headers: List[str], rows: List[List[object]]) -> bytes:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = sheet_name
    worksheet.append(headers)

    for column_index, header in enumerate(headers, start=1):
        cell = worksheet.cell(row=1, column=column_index)
        cell.font = Font(bold=True)
        worksheet.column_dimensions[cell.column_letter].width = max(16, len(header) + 2)

    for row in rows:
        worksheet.append(row)

    stream = BytesIO()
    workbook.save(stream)
    workbook.close()
    stream.seek(0)
    return stream.getvalue()


def build_excel_response(sheet_name: str, headers: List[str], rows: List[List[object]], filename: str) -> Response:
    file_bytes = build_excel_file(sheet_name=sheet_name, headers=headers, rows=rows)
    return Response(
        content=file_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename={filename}'},
    )

@api_router.post("/payroll/generate", response_model=dict)
async def generate_payroll(
    data: PayrollCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.HR, UserRole.ADMIN))
):
    """Generate payroll for a specific month"""
    # Check subscription status before allowing payroll generation
    result = await db.execute(select(Company).where(Company.id == current_user.company_id))
    company = result.scalar_one_or_none()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    is_active, message = check_subscription_status(company)
    if not is_active:
        raise HTTPException(
            status_code=403, 
            detail=f"Payroll generation blocked: {message}"
        )
    
    month = data.month
    year = data.year
    
    # Get employees to process
    if data.employee_ids:
        result = await db.execute(
            select(Employee).where(
                Employee.company_id == current_user.company_id,
                Employee.emp_id.in_(data.employee_ids)
            )
        )
    else:
        result = await db.execute(
            select(Employee).where(
                Employee.company_id == current_user.company_id,
                Employee.status == EmployeeStatus.ACTIVE
            )
        )
    
    employees = result.scalars().all()
    success_count = 0
    error_count = 0
    errors = []
    
    for employee in employees:
        try:
            # Check if payroll already exists
            existing = await db.execute(
                select(Payroll).where(
                    and_(
                        Payroll.emp_id == employee.emp_id,
                        Payroll.month == month,
                        Payroll.year == year
                    )
                )
            )
            if existing.scalar_one_or_none():
                error_count += 1
                errors.append(f"Payroll already exists for {employee.emp_id}")
                continue
            
            # Get salary structure
            salary_result = await db.execute(
                select(SalaryStructure).where(SalaryStructure.emp_id == employee.emp_id)
            )
            salary_structure = salary_result.scalar_one_or_none()
            
            if not salary_structure:
                error_count += 1
                errors.append(f"No salary structure for {employee.emp_id}")
                continue
            
            # Calculate paid days from attendance (Present = 1, HalfDay = 0.5)
            from_date = datetime(year, month, 1, tzinfo=timezone.utc)
            if month == 12:
                to_date = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
            else:
                to_date = datetime(year, month + 1, 1, tzinfo=timezone.utc)
            
            attendance_result = await db.execute(
                select(Attendance).where(
                    and_(
                        Attendance.emp_id == employee.emp_id,
                        Attendance.date >= from_date,
                        Attendance.date < to_date
                    )
                )
            )
            attendances = attendance_result.scalars().all()
            
            # Calculate paid days: Present = 1, HalfDay = 0.5, Leave = 0, Absent = 0
            paid_days = 0.0
            for att in attendances:
                if att.status == AttendanceStatus.PRESENT:
                    paid_days += 1.0
                elif att.status == AttendanceStatus.HALF_DAY:
                    paid_days += 0.5
                elif att.status == AttendanceStatus.LEAVE:
                    paid_days += 1.0  # Paid leave
            
            # Validation: Require at least some attendance before generating payroll
            if paid_days == 0 and len(attendances) == 0:
                error_count += 1
                errors.append(f"No attendance records for {employee.emp_id} in {month}/{year}")
                continue
            
            # Get OT hours and advances
            ot_result = await db.execute(
                select(func.sum(OTAdvance.ot_hours), func.sum(OTAdvance.advance_amount)).where(
                    and_(
                        OTAdvance.emp_id == employee.emp_id,
                        OTAdvance.date >= from_date,
                        OTAdvance.date < to_date
                    )
                )
            )
            ot_data = ot_result.one()
            ot_hours = ot_data[0] or 0.0
            advance_amount = ot_data[1] or 0.0
            
            # Calculate payroll
            payroll_calc = calculate_payroll(salary_structure, paid_days, ot_hours, advance_amount)
            
            # Create payroll record
            payroll = Payroll(
                emp_id=employee.emp_id,
                month=month,
                year=year,
                created_by=current_user.id,
                **payroll_calc
            )
            db.add(payroll)
            success_count += 1
            
        except Exception as e:
            error_count += 1
            errors.append(f"Error for {employee.emp_id}: {str(e)}")
    
    await db.commit()
    
    return {
        "success_count": success_count,
        "error_count": error_count,
        "errors": errors
    }

@api_router.get("/payroll", response_model=List[PayrollResponse])
async def get_payroll(
    month: int,
    year: int,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Payroll).join(
        Employee, Payroll.emp_id == Employee.emp_id
    ).options(selectinload(Payroll.employee)).where(
        and_(
            Employee.company_id == current_user.company_id,
            Payroll.month == month,
            Payroll.year == year
        )
    )
    
    if status:
        query = query.where(Payroll.status == status)
    
    query = query.order_by(Payroll.emp_id)
    result = await db.execute(query)
    payrolls = result.scalars().all()
    
    return [PayrollResponse(
        id=p.id,
        emp_id=p.emp_id,
        employee_name=p.employee.name if p.employee else None,
        month=p.month,
        year=p.year,
        paid_days=p.paid_days,
        basic_earned=p.basic_earned,
        vda=p.vda,
        hra=p.hra,
        special_allowance=p.special_allowance,
        telephone_allowance=p.telephone_allowance,
        other_allowance=p.other_allowance,
        conveyance=p.conveyance,
        ot_hours=p.ot_hours,
        ot_amount=p.ot_amount,
        gross_earnings=p.gross_earnings,
        pf_employee=p.pf_employee,
        pf_employer=p.pf_employer,
        esi_employee=p.esi_employee,
        esi_employer=p.esi_employer,
        lwf=p.lwf,
        advance_deduction=p.advance_deduction,
        other_deduction=p.other_deduction,
        total_deductions=p.total_deductions,
        net_pay=p.net_pay,
        status=p.status,
        created_at=p.created_at
    ) for p in payrolls]

@api_router.post("/payroll/approve", response_model=dict)
async def approve_payroll(
    data: PayrollApprovalCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.HR, UserRole.ACCOUNTS, UserRole.ADMIN))
):
    """Approve or reject payroll records"""
    success_count = 0
    
    for payroll_id in data.payroll_ids:
        result = await db.execute(
            select(Payroll)
            .options(selectinload(Payroll.employee))
            .join(Employee, Payroll.emp_id == Employee.emp_id)
            .where(
                Payroll.id == payroll_id,
                Employee.company_id == current_user.company_id
            )
        )
        payroll = result.scalar_one_or_none()
        
        if not payroll:
            continue
        
        # Create approval record
        approval = PayrollApproval(
            payroll_id=payroll_id,
            approved_by=current_user.id,
            approval_level=current_user.role.value,
            action=data.action,
            remarks=data.remarks
        )
        db.add(approval)
        
        # Update payroll status
        if data.action == "approve":
            if current_user.role == UserRole.HR:
                payroll.status = PayrollStatus.PENDING_ACCOUNTS
            elif current_user.role in [UserRole.ACCOUNTS, UserRole.ADMIN]:
                payroll.status = PayrollStatus.APPROVED
        elif data.action == "reject":
            payroll.status = PayrollStatus.DRAFT
        
        success_count += 1
    
    await db.commit()
    
    return {"success_count": success_count, "message": f"{data.action.capitalize()}d {success_count} payroll records"}


# =============================================================================
# REPORT EXPORT ENDPOINTS
# =============================================================================

@api_router.get("/reports/employees/export")
async def export_employee_master_report(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Employee)
        .options(selectinload(Employee.trade), selectinload(Employee.current_site))
        .where(Employee.company_id == current_user.company_id)
        .order_by(Employee.name)
    )
    employees = result.scalars().all()

    rows = [[
        employee.emp_id,
        employee.name,
        employee.trade.name if employee.trade else "",
        employee.current_site.name if employee.current_site else "",
        employee.mobile or "",
        employee.status.value,
    ] for employee in employees]

    return build_excel_response(
        sheet_name="Employee Master",
        headers=["Emp ID", "Name", "Trade", "Site", "Mobile", "Status"],
        rows=rows,
        filename="employee-master-report.xlsx",
    )


@api_router.get("/reports/attendance/export")
async def export_attendance_report(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from_date = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        to_date = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        to_date = datetime(year, month + 1, 1, tzinfo=timezone.utc)

    result = await db.execute(
        select(Attendance)
        .join(Employee, Attendance.emp_id == Employee.emp_id)
        .options(selectinload(Attendance.employee), selectinload(Attendance.site))
        .where(
            Employee.company_id == current_user.company_id,
            Attendance.date >= from_date,
            Attendance.date < to_date,
        )
        .order_by(Attendance.date.desc(), Attendance.emp_id)
    )
    attendances = result.scalars().all()

    rows = [[
        attendance.date.astimezone(timezone.utc).strftime("%Y-%m-%d"),
        attendance.emp_id,
        attendance.employee.name if attendance.employee else "",
        attendance.site.name if attendance.site else "",
        attendance.status.value,
    ] for attendance in attendances]

    return build_excel_response(
        sheet_name="Attendance Report",
        headers=["Date", "Emp ID", "Name", "Site", "Status"],
        rows=rows,
        filename=f"attendance-report-{year}-{month:02d}.xlsx",
    )


@api_router.get("/reports/payroll/export")
async def export_payroll_summary_report(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Payroll)
        .join(Employee, Payroll.emp_id == Employee.emp_id)
        .options(selectinload(Payroll.employee))
        .where(
            Employee.company_id == current_user.company_id,
            Payroll.month == month,
            Payroll.year == year,
        )
        .order_by(Payroll.emp_id)
    )
    payrolls = result.scalars().all()

    rows = [[
        payroll.emp_id,
        payroll.employee.name if payroll.employee else "",
        payroll.paid_days,
        payroll.gross_earnings,
        payroll.total_deductions,
        payroll.net_pay,
    ] for payroll in payrolls]

    return build_excel_response(
        sheet_name="Payroll Summary",
        headers=["Emp ID", "Name", "Days", "Gross", "Deductions", "Net Pay"],
        rows=rows,
        filename=f"payroll-summary-{year}-{month:02d}.xlsx",
    )

# =============================================================================
# DASHBOARD ENDPOINTS
# =============================================================================

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Total active employees
    emp_result = await db.execute(
        select(func.count(Employee.emp_id)).where(
            Employee.company_id == current_user.company_id,
            Employee.status == EmployeeStatus.ACTIVE
        )
    )
    total_active_employees = emp_result.scalar() or 0
    
    # Total sites
    site_result = await db.execute(
        select(func.count(Site.id)).where(
            Site.company_id == current_user.company_id,
            Site.is_active.is_(True)
        )
    )
    total_sites = site_result.scalar() or 0
    
    # Pending attendance (example: current month)
    now = datetime.now(timezone.utc)
    from_date = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    
    att_result = await db.execute(
        select(func.count(Attendance.id))
        .join(Employee, Attendance.emp_id == Employee.emp_id)
        .where(
            Employee.company_id == current_user.company_id,
            Attendance.date >= from_date
        )
    )
    attendance_count = att_result.scalar() or 0
    
    # Pending payroll
    payroll_result = await db.execute(
        select(func.count(Payroll.id))
        .join(Employee, Payroll.emp_id == Employee.emp_id)
        .where(
            Employee.company_id == current_user.company_id,
            or_(
                Payroll.status == PayrollStatus.PENDING_HR,
                Payroll.status == PayrollStatus.PENDING_ACCOUNTS
            )
        )
    )
    pending_payroll_count = payroll_result.scalar() or 0
    
    # Current month payroll cost
    cost_result = await db.execute(
        select(func.sum(Payroll.net_pay))
        .join(Employee, Payroll.emp_id == Employee.emp_id)
        .where(
            and_(
                Employee.company_id == current_user.company_id,
                Payroll.month == now.month,
                Payroll.year == now.year
            )
        )
    )
    current_month_payroll_cost = cost_result.scalar() or 0.0
    
    # Site-wise count
    site_count_result = await db.execute(
        select(
            Site.name,
            func.count(Employee.emp_id)
        )
        .join(Employee, Employee.current_site_id == Site.id, isouter=True)
        .where(and_(
            Site.company_id == current_user.company_id,
            Site.is_active.is_(True),
            Employee.company_id == current_user.company_id,
            Employee.status == EmployeeStatus.ACTIVE
        ))
        .group_by(Site.name)
    )
    site_wise_count = [{"site_name": row[0], "count": row[1]} for row in site_count_result.all()]
    
    return DashboardStats(
        total_active_employees=total_active_employees,
        total_sites=total_sites,
        pending_attendance_count=attendance_count,
        pending_payroll_count=pending_payroll_count,
        current_month_payroll_cost=float(current_month_payroll_cost),
        site_wise_count=site_wise_count
    )

@api_router.get("/")
async def root():
    return {"message": "Payroll & Labour Management System API"}

# Include router and middleware


# =============================================================================
# WHATSAPP ATTENDANCE INTAKE ENDPOINTS
# =============================================================================

from integrations import (
    WhatsAppAttendanceParser, send_whatsapp_message, 
    RazorpaySubscriptionManager, check_subscription_status, PLAN_PRICING,
    razorpay_client
)
from fastapi import Form, BackgroundTasks

@api_router.post("/whatsapp/webhook")
async def whatsapp_webhook(
    From: str = Form(...),
    Body: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Receive WhatsApp messages for attendance, OT, advance"""
    try:
        # Find supervisor user by phone number (assuming mobile stored in user table)
        # For now, we'll use a simple approach - supervisor sends their email first
        # Format: "LOGIN email@company.com" to register their WhatsApp number
        
        message_body = Body.strip()
        
        # Parse the message
        parsed = WhatsAppAttendanceParser.parse_message(message_body)
        
        if not parsed:
            send_whatsapp_message(From, "❌ Invalid format. Use:\nATT <EmpID> <Status> <Site>\nOT <EmpID> <Hours> <Site>\nADV <EmpID> <Amount> <Site>")
            return {"status": "invalid_format"}
        
        # For demo purposes, assuming first supervisor in default company
        # In production, you'd lookup supervisor by phone number
        result = await db.execute(
            select(User).where(User.role == UserRole.SUPERVISOR).limit(1)
        )
        supervisor = result.scalar_one_or_none()
        
        if not supervisor:
            send_whatsapp_message(From, "❌ No supervisor account found")
            return {"status": "no_supervisor"}
        
        company_id = supervisor.company_id
        
        # Find site by code
        site_result = await db.execute(
            select(Site).where(
                Site.company_id == company_id,
                Site.code == parsed['site_code']
            )
        )
        site = site_result.scalar_one_or_none()
        
        if not site:
            send_whatsapp_message(From, f"❌ Site '{parsed['site_code']}' not found")
            return {"status": "site_not_found"}
        
        # Process based on type
        if parsed['type'] == 'attendance':
            # Check if employee exists
            emp_result = await db.execute(
                select(Employee).where(
                    Employee.company_id == company_id,
                    Employee.emp_id == parsed['emp_id']
                )
            )
            employee = emp_result.scalar_one_or_none()
            
            if not employee:
                send_whatsapp_message(From, f"❌ Employee '{parsed['emp_id']}' not found")
                return {"status": "employee_not_found"}
            
            # Create attendance record
            attendance = Attendance(
                emp_id=parsed['emp_id'],
                site_id=site.id,
                date=parsed['date'],
                status=AttendanceStatus(parsed['status']),
                created_by=supervisor.id
            )
            db.add(attendance)
            await db.commit()
            
            send_whatsapp_message(
                From, 
                f"✅ Attendance marked:\n{employee.name} - {parsed['status']}\nSite: {site.name}\nDate: {parsed['date'].date()}"
            )
            return {"status": "success", "type": "attendance"}
        
        elif parsed['type'] == 'ot':
            # Create OT record
            ot_record = OTAdvance(
                emp_id=parsed['emp_id'],
                site_id=site.id,
                date=parsed['date'],
                ot_hours=parsed['hours'],
                advance_amount=0,
                created_by=supervisor.id
            )
            db.add(ot_record)
            await db.commit()
            
            send_whatsapp_message(
                From,
                f"✅ OT recorded:\nEmployee: {parsed['emp_id']}\nHours: {parsed['hours']}\nSite: {site.name}"
            )
            return {"status": "success", "type": "ot"}
        
        elif parsed['type'] == 'advance':
            # Create advance record
            adv_record = OTAdvance(
                emp_id=parsed['emp_id'],
                site_id=site.id,
                date=parsed['date'],
                ot_hours=0,
                advance_amount=parsed['amount'],
                remarks=f"WhatsApp entry by {supervisor.full_name}",
                created_by=supervisor.id
            )
            db.add(adv_record)
            await db.commit()
            
            send_whatsapp_message(
                From,
                f"✅ Advance recorded:\nEmployee: {parsed['emp_id']}\nAmount: ₹{parsed['amount']}\nSite: {site.name}"
            )
            return {"status": "success", "type": "advance"}
        
    except Exception as e:
        print(f"WhatsApp webhook error: {e}")
        send_whatsapp_message(From, f"❌ Error processing request: {str(e)}")
        return {"status": "error", "message": str(e)}

# =============================================================================
# RAZORPAY SUBSCRIPTION ENDPOINTS
# =============================================================================

class RazorpayOrderCreate(BaseModel):
    plan: SubscriptionPlan
    payment_type: str = "subscription"  # or "one_time"

class RazorpayPaymentVerify(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
    company_id: str

@api_router.post("/subscription/create-order")
async def create_subscription_order(
    order_data: RazorpayOrderCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create Razorpay order for subscription payment"""
    try:
        plan_config = PLAN_PRICING.get(order_data.plan.name)
        
        if not plan_config:
            raise HTTPException(status_code=400, detail="Invalid plan")
        
        if plan_config['amount'] == 0:
            raise HTTPException(status_code=400, detail="Cannot create order for free plan")
        
        # Create Razorpay order
        order = RazorpaySubscriptionManager.create_order(
            amount=plan_config['amount'],
            receipt=f"sub_{current_user.company_id}_{datetime.now().timestamp()}"
        )
        
        if not order:
            raise HTTPException(status_code=500, detail="Failed to create Razorpay order")
        
        return {
            "order_id": order['id'],
            "amount": order['amount'],
            "currency": order['currency'],
            "plan": order_data.plan.value,
            "key_id": os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_placeholder')
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/subscription/verify-payment")
async def verify_subscription_payment(
    payment_data: RazorpayPaymentVerify,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Verify Razorpay payment and activate subscription"""
    try:
        # Verify signature
        is_valid = RazorpaySubscriptionManager.verify_payment_signature(
            payment_data.razorpay_order_id,
            payment_data.razorpay_payment_id,
            payment_data.razorpay_signature
        )
        
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid payment signature")
        
        # Get company
        result = await db.execute(select(Company).where(Company.id == current_user.company_id))
        company = result.scalar_one_or_none()
        
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")
        
        # Fetch payment details from Razorpay
        payment = razorpay_client.payment.fetch(payment_data.razorpay_payment_id)
        
        # Determine plan from amount
        plan_name = None
        for plan, config in PLAN_PRICING.items():
            if config['amount'] == payment['amount']:
                plan_name = plan
                break
        
        if not plan_name:
            raise HTTPException(status_code=400, detail="Could not determine plan from payment amount")
        
        # Update company subscription
        now = datetime.now(timezone.utc)
        company.subscription_status = 'active'
        company.plan = SubscriptionPlan[plan_name]
        company.max_employees = PLAN_PRICING[plan_name]['max_employees']
        company.current_period_start = now
        company.current_period_end = now + timedelta(days=30)
        company.next_billing_date = now + timedelta(days=30)
        company.last_payment_date = now
        company.last_payment_amount = payment['amount'] / 100  # Convert paise to rupees
        
        await db.commit()
        
        return {
            "status": "success",
            "message": f"Subscription activated for {plan_name} plan",
            "company_id": company.id,
            "plan": company.plan.value,
            "next_billing_date": company.next_billing_date.isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/subscription/webhook")
async def razorpay_webhook(
    request: dict,
    db: AsyncSession = Depends(get_db)
):
    """Handle Razorpay webhooks for subscription events"""
    try:
        event = request.get('event')
        payload = request.get('payload', {})
        
        if event == 'payment.captured':
            # Payment successful
            _payment = payload.get('payment', {}).get('entity', {})
            # Update company subscription status
            pass
        
        elif event == 'payment.failed':
            # Payment failed
            _payment = payload.get('payment', {}).get('entity', {})
            # Notify company about failed payment
            pass
        
        elif event == 'subscription.charged':
            # Subscription renewal successful
            _subscription = payload.get('subscription', {}).get('entity', {})
            # Extend subscription period
            pass
        
        elif event == 'subscription.cancelled':
            # Subscription cancelled
            _subscription = payload.get('subscription', {}).get('entity', {})
            # Mark company as cancelled
            pass
        
        return {"status": "processed"}
    
    except Exception as e:
        print(f"Webhook error: {e}")
        return {"status": "error", "message": str(e)}

@api_router.get("/subscription/status")
async def get_subscription_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current subscription status for company"""
    result = await db.execute(select(Company).where(Company.id == current_user.company_id))
    company = result.scalar_one_or_none()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    is_active, message = check_subscription_status(company)
    
    return {
        "company_id": company.id,
        "company_name": company.company_name,
        "plan": company.plan.value,
        "subscription_status": company.subscription_status,
        "is_active": is_active,
        "message": message,
        "max_employees": company.max_employees,
        "trial_end_date": company.trial_end_date.isoformat() if company.trial_end_date else None,
        "current_period_end": company.current_period_end.isoformat() if company.current_period_end else None,
        "next_billing_date": company.next_billing_date.isoformat() if company.next_billing_date else None,
        "last_payment_date": company.last_payment_date.isoformat() if company.last_payment_date else None,
        "last_payment_amount": company.last_payment_amount
    }

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
