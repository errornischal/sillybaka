from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum
import uuid

# Enums
class PaymentMode(str, Enum):
    YEARLY = "Y"
    HALF_YEARLY = "HY"  
    QUARTERLY = "Q"
    MONTHLY = "M"

class PolicyStatus(str, Enum):
    INFORCE = "Inforce"
    LAPSE = "Lapse"
    PURE_LAPSE = "Pure Lapse"
    PAID_UP = "Paid Up"
    UNKNOWN = "Unknown"

class NotificationType(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

class BackupType(str, Enum):
    AUTO = "auto"
    MANUAL = "manual"

class UserRole(str, Enum):
    ADMIN = "admin"
    AGENT = "agent"

# User Models
class UserBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole = UserRole.AGENT

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    profile_picture: Optional[str] = None

class User(UserBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    uid: str = Field(default_factory=lambda: str(uuid.uuid4()))
    profile_picture: Optional[str] = None
    email_verified: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserInDB(User):
    hashed_password: str

# Policy Models
class PolicyBase(BaseModel):
    policy_no: str
    insuree_name: str
    dob: Optional[date] = None
    sum_assured: float = 0.0
    premium: float = 0.0
    payment_mode: PaymentMode
    plan: Optional[str] = None
    plan_no: Optional[str] = None
    term: int = 0
    paying_term: int = 0
    doc: Optional[date] = None
    premium_paid_date: Optional[date] = None
    mobile_no: Optional[str] = None
    agent_code: Optional[str] = None
    agent_name: Optional[str] = None
    branch: Optional[str] = None
    nominee: Optional[str] = None
    address: Optional[str] = None
    remarks: Optional[str] = None
    loan_balance: float = 0.0
    date_of_loan: Optional[date] = None
    loan_interest_rate: float = 10.0
    photo_url: Optional[str] = None

class PolicyCreate(PolicyBase):
    pass

class PolicyUpdate(BaseModel):
    policy_no: Optional[str] = None
    insuree_name: Optional[str] = None
    dob: Optional[date] = None
    sum_assured: Optional[float] = None
    premium: Optional[float] = None
    payment_mode: Optional[PaymentMode] = None
    plan: Optional[str] = None
    plan_no: Optional[str] = None
    term: Optional[int] = None
    paying_term: Optional[int] = None
    doc: Optional[date] = None
    premium_paid_date: Optional[date] = None
    mobile_no: Optional[str] = None
    agent_code: Optional[str] = None
    agent_name: Optional[str] = None
    branch: Optional[str] = None
    nominee: Optional[str] = None
    address: Optional[str] = None
    remarks: Optional[str] = None
    loan_balance: Optional[float] = None
    date_of_loan: Optional[date] = None
    loan_interest_rate: Optional[float] = None
    photo_url: Optional[str] = None
    status: Optional[PolicyStatus] = None

class Policy(PolicyBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    due_date: Optional[date] = None
    maturity_date: Optional[date] = None
    fup_date: Optional[date] = None
    status: PolicyStatus = PolicyStatus.UNKNOWN
    installments_paid: int = 0
    total_premium_paid: float = 0.0
    available_loan: float = 0.0
    accrued_bonus: float = 0.0
    late_fine: float = 0.0
    loan_interest: float = 0.0
    total_loan_with_interest: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Notification Models
class NotificationBase(BaseModel):
    type: NotificationType = NotificationType.INFO
    title: str
    message: str

class NotificationCreate(NotificationBase):
    pass

class Notification(NotificationBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    read_status: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Backup Models
class BackupBase(BaseModel):
    name: Optional[str] = None
    type: BackupType = BackupType.MANUAL

class BackupCreate(BackupBase):
    pass

class Backup(BackupBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    backup_data: str
    policy_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Activity Models
class ActivityBase(BaseModel):
    action: str
    details: Optional[str] = None

class ActivityCreate(ActivityBase):
    pass

class Activity(ActivityBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Settings Models
class UserSettingsBase(BaseModel):
    auto_save: bool = True
    auto_backup: bool = True
    notifications: bool = True
    dark_mode: bool = False
    backup_frequency: str = "weekly"

class UserSettingsUpdate(UserSettingsBase):
    pass

class UserSettings(UserSettingsBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    last_auto_backup: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Authentication Models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class LoginRequest(BaseModel):
    email: str
    password: str

# Dashboard Models
class DashboardStats(BaseModel):
    total_policies: int
    active_policies: int
    due_renewals: int
    total_premium: float
    monthly_premium: float
    recent_activities: List[Activity]

# Search and Filter Models
class PolicyFilter(BaseModel):
    status: Optional[PolicyStatus] = None
    payment_mode: Optional[PaymentMode] = None
    agent_code: Optional[str] = None
    branch: Optional[str] = None
    due_from: Optional[date] = None
    due_to: Optional[date] = None
    search: Optional[str] = None

class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 10
    sort_by: str = "created_at"
    sort_order: str = "desc"