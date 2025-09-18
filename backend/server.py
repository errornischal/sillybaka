from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Query, File, UploadFile
from fastapi.security import HTTPBearer
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import os
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta, date
import json

from .models import *
from .auth import (
    authenticate_user, create_access_token, get_current_user_dependency,
    get_password_hash, ACCESS_TOKEN_EXPIRE_MINUTES
)
from .utils import (
    calculate_due_date, calculate_maturity_date, calculate_loan_interest,
    calculate_available_loan, get_policy_status, create_backup_data,
    parse_backup_data, get_dashboard_insights
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Insurance Management API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")
security = HTTPBearer()

# Dependency to get database
async def get_database() -> AsyncIOMotorDatabase:
    return db

# Dependency to get current user with database
get_current_user = get_current_user_dependency(db)

# Authentication Routes
@api_router.post("/auth/register", response_model=User)
async def register_user(user_data: UserCreate, database: AsyncIOMotorDatabase = Depends(get_database)):
    """Register a new user."""
    # Check if user already exists
    existing_user = await database.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = UserInDB(
        **user_data.dict(exclude={"password"}),
        hashed_password=hashed_password
    )
    
    await database.users.insert_one(user.dict())
    
    # Create default settings
    settings = UserSettings(user_id=user.id)
    await database.user_settings.insert_one(settings.dict())
    
    # Log activity
    activity = Activity(
        user_id=user.id,
        action="User Registration",
        details=f"New user registered: {user.name}"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    return User(**user.dict())

@api_router.post("/auth/login", response_model=Token)
async def login_user(form_data: LoginRequest, database: AsyncIOMotorDatabase = Depends(get_database)):
    """Login user and return access token."""
    user = await authenticate_user(database, form_data.email, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    # Log activity
    activity = Activity(
        user_id=user.id,
        action="User Login",
        details=f"User logged in: {user.name}"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.get("/auth/me", response_model=User)
async def get_current_user_info(current_user: UserInDB = Depends(get_current_user)):
    """Get current user information."""
    return User(**current_user.dict())

# User Management Routes
@api_router.put("/users/profile", response_model=User)
async def update_profile(
    user_update: UserUpdate,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update user profile."""
    update_data = {k: v for k, v in user_update.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    await database.users.update_one(
        {"id": current_user.id},
        {"$set": update_data}
    )
    
    # Log activity
    activity = Activity(
        user_id=current_user.id,
        action="Profile Update",
        details="User profile updated"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    updated_user = await database.users.find_one({"id": current_user.id})
    return User(**updated_user)

# Policy Management Routes
@api_router.post("/policies", response_model=Policy)
async def create_policy(
    policy_data: PolicyCreate,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create a new policy."""
    # Check if policy number already exists for user
    existing_policy = await database.policies.find_one({
        "user_id": current_user.id,
        "policy_no": policy_data.policy_no
    })
    if existing_policy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Policy number already exists"
        )
    
    policy = Policy(**policy_data.dict(), user_id=current_user.id)
    
    # Calculate dates and status
    if policy.doc:
        policy.due_date = calculate_due_date(policy.doc, policy.payment_mode)
        policy.maturity_date = calculate_maturity_date(policy.doc, policy.term)
    
    if policy.premium_paid_date:
        policy.status = get_policy_status(
            policy.installments_paid,
            policy.paying_term,
            policy.premium_paid_date,
            policy.payment_mode
        )
    
    # Calculate available loan
    policy.available_loan = calculate_available_loan(
        policy.sum_assured, policy.installments_paid, policy.paying_term
    )
    
    # Calculate loan interest if applicable
    if policy.loan_balance and policy.date_of_loan:
        policy.loan_interest = calculate_loan_interest(
            policy.loan_balance, policy.loan_interest_rate, policy.date_of_loan
        )
        policy.total_loan_with_interest = policy.loan_balance + policy.loan_interest
    
    await database.policies.insert_one(policy.dict())
    
    # Log activity
    activity = Activity(
        user_id=current_user.id,
        action="Policy Created",
        details=f"New policy created: {policy.policy_no}"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    return policy

@api_router.get("/policies", response_model=List[Policy])
async def get_policies(
    status: Optional[PolicyStatus] = None,
    payment_mode: Optional[PaymentMode] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get policies with filtering and pagination."""
    query = {"user_id": current_user.id}
    
    if status:
        query["status"] = status
    if payment_mode:
        query["payment_mode"] = payment_mode
    if search:
        query["$or"] = [
            {"policy_no": {"$regex": search, "$options": "i"}},
            {"insuree_name": {"$regex": search, "$options": "i"}},
            {"agent_name": {"$regex": search, "$options": "i"}}
        ]
    
    skip = (page - 1) * per_page
    policies_cursor = database.policies.find(query).skip(skip).limit(per_page).sort("created_at", -1)
    policies = await policies_cursor.to_list(length=per_page)
    
    return [Policy(**policy) for policy in policies]

@api_router.get("/policies/{policy_id}", response_model=Policy)
async def get_policy(
    policy_id: str,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get a specific policy."""
    policy = await database.policies.find_one({
        "id": policy_id,
        "user_id": current_user.id
    })
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    return Policy(**policy)

@api_router.put("/policies/{policy_id}", response_model=Policy)
async def update_policy(
    policy_id: str,
    policy_update: PolicyUpdate,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update a policy."""
    existing_policy = await database.policies.find_one({
        "id": policy_id,
        "user_id": current_user.id
    })
    if not existing_policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    update_data = {k: v for k, v in policy_update.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    # Recalculate dates if needed
    if "doc" in update_data or "payment_mode" in update_data:
        doc = update_data.get("doc", existing_policy["doc"])
        payment_mode = update_data.get("payment_mode", existing_policy["payment_mode"])
        if doc:
            update_data["due_date"] = calculate_due_date(doc, payment_mode)
    
    await database.policies.update_one(
        {"id": policy_id},
        {"$set": update_data}
    )
    
    # Log activity
    activity = Activity(
        user_id=current_user.id,
        action="Policy Updated",
        details=f"Policy updated: {existing_policy['policy_no']}"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    updated_policy = await database.policies.find_one({"id": policy_id})
    return Policy(**updated_policy)

@api_router.delete("/policies/{policy_id}")
async def delete_policy(
    policy_id: str,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Delete a policy."""
    policy = await database.policies.find_one({
        "id": policy_id,
        "user_id": current_user.id
    })
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    await database.policies.delete_one({"id": policy_id})
    
    # Log activity
    activity = Activity(
        user_id=current_user.id,
        action="Policy Deleted",
        details=f"Policy deleted: {policy['policy_no']}"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    return {"message": "Policy deleted successfully"}

# Dashboard Routes
@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get dashboard statistics."""
    policies_cursor = database.policies.find({"user_id": current_user.id})
    policies = await policies_cursor.to_list(length=None)
    policies_obj = [Policy(**policy) for policy in policies]
    
    # Get recent activities
    activities_cursor = database.recent_activities.find({"user_id": current_user.id}).sort("created_at", -1).limit(5)
    activities = await activities_cursor.to_list(length=5)
    recent_activities = [Activity(**activity) for activity in activities]
    
    insights = get_dashboard_insights(policies_obj)
    
    return DashboardStats(
        total_policies=insights["total_policies"],
        active_policies=insights["active_policies"],
        due_renewals=insights["due_renewals"],
        total_premium=insights["total_premium"],
        monthly_premium=insights["monthly_premium"],
        recent_activities=recent_activities
    )

@api_router.get("/dashboard/insights")
async def get_dashboard_insights_detailed(
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get detailed dashboard insights."""
    policies_cursor = database.policies.find({"user_id": current_user.id})
    policies = await policies_cursor.to_list(length=None)
    policies_obj = [Policy(**policy) for policy in policies]
    
    return get_dashboard_insights(policies_obj)

# Notification Routes
@api_router.get("/notifications", response_model=List[Notification])
async def get_notifications(
    unread_only: bool = False,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get user notifications."""
    query = {"user_id": current_user.id}
    if unread_only:
        query["read_status"] = False
    
    notifications_cursor = database.notifications.find(query).sort("created_at", -1).limit(50)
    notifications = await notifications_cursor.to_list(length=50)
    
    return [Notification(**notification) for notification in notifications]

@api_router.post("/notifications", response_model=Notification)
async def create_notification(
    notification_data: NotificationCreate,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create a new notification."""
    notification = Notification(**notification_data.dict(), user_id=current_user.id)
    await database.notifications.insert_one(notification.dict())
    return notification

@api_router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Mark notification as read."""
    result = await database.notifications.update_one(
        {"id": notification_id, "user_id": current_user.id},
        {"$set": {"read_status": True}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    return {"message": "Notification marked as read"}

# Backup Routes
@api_router.get("/backups", response_model=List[Backup])
async def get_backups(
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get user backups."""
    backups_cursor = database.backups.find({"user_id": current_user.id}).sort("created_at", -1)
    backups = await backups_cursor.to_list(length=None)
    
    return [Backup(**backup) for backup in backups]

@api_router.post("/backups", response_model=Backup)
async def create_backup(
    backup_data: BackupCreate,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create a manual backup."""
    # Get all policies for backup
    policies_cursor = database.policies.find({"user_id": current_user.id})
    policies = await policies_cursor.to_list(length=None)
    policies_obj = [Policy(**policy) for policy in policies]
    
    backup = Backup(
        **backup_data.dict(),
        user_id=current_user.id,
        backup_data=create_backup_data(policies_obj),
        policy_count=len(policies_obj)
    )
    
    await database.backups.insert_one(backup.dict())
    
    # Log activity
    activity = Activity(
        user_id=current_user.id,
        action="Backup Created",
        details=f"Manual backup created with {len(policies_obj)} policies"
    )
    await database.recent_activities.insert_one(activity.dict())
    
    return backup

# Settings Routes
@api_router.get("/settings", response_model=UserSettings)
async def get_user_settings(
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get user settings."""
    settings = await database.user_settings.find_one({"user_id": current_user.id})
    if not settings:
        # Create default settings
        settings = UserSettings(user_id=current_user.id)
        await database.user_settings.insert_one(settings.dict())
    
    return UserSettings(**settings)

@api_router.put("/settings", response_model=UserSettings)
async def update_user_settings(
    settings_update: UserSettingsUpdate,
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update user settings."""
    update_data = settings_update.dict()
    update_data["updated_at"] = datetime.utcnow()
    
    await database.user_settings.update_one(
        {"user_id": current_user.id},
        {"$set": update_data},
        upsert=True
    )
    
    updated_settings = await database.user_settings.find_one({"user_id": current_user.id})
    return UserSettings(**updated_settings)

# Activity Routes
@api_router.get("/activities", response_model=List[Activity])
async def get_activities(
    limit: int = Query(20, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
    database: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get recent activities."""
    activities_cursor = database.recent_activities.find({"user_id": current_user.id}).sort("created_at", -1).limit(limit)
    activities = await activities_cursor.to_list(length=limit)
    
    return [Activity(**activity) for activity in activities]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
