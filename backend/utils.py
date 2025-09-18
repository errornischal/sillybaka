from datetime import datetime, date, timedelta
from typing import List, Dict, Any
from .models import Policy, PaymentMode, PolicyStatus
import json

def calculate_due_date(doc: date, payment_mode: PaymentMode) -> date:
    """Calculate next due date based on date of commencement and payment mode."""
    if payment_mode == PaymentMode.YEARLY:
        return date(doc.year + 1, doc.month, doc.day)
    elif payment_mode == PaymentMode.HALF_YEARLY:
        if doc.month <= 6:
            return date(doc.year, doc.month + 6, doc.day)
        else:
            return date(doc.year + 1, doc.month - 6, doc.day)
    elif payment_mode == PaymentMode.QUARTERLY:
        if doc.month <= 9:
            return date(doc.year, doc.month + 3, doc.day)
        else:
            return date(doc.year + 1, doc.month - 9, doc.day)
    elif payment_mode == PaymentMode.MONTHLY:
        if doc.month == 12:
            return date(doc.year + 1, 1, doc.day)
        else:
            return date(doc.year, doc.month + 1, doc.day)
    return doc

def calculate_maturity_date(doc: date, term: int) -> date:
    """Calculate maturity date based on date of commencement and term."""
    return date(doc.year + term, doc.month, doc.day)

def calculate_loan_interest(loan_balance: float, interest_rate: float, date_of_loan: date) -> float:
    """Calculate loan interest based on balance, rate, and time elapsed."""
    if not loan_balance or not date_of_loan:
        return 0.0
    
    days_elapsed = (datetime.now().date() - date_of_loan).days
    years_elapsed = days_elapsed / 365.25
    interest = loan_balance * (interest_rate / 100) * years_elapsed
    return round(interest, 2)

def calculate_available_loan(sum_assured: float, installments_paid: int, paying_term: int) -> float:
    """Calculate available loan amount based on policy details."""
    if installments_paid < 3:  # Usually loans available after 3 years
        return 0.0
    
    loan_percentage = min(0.9, installments_paid / paying_term * 0.9)  # Max 90%
    return round(sum_assured * loan_percentage, 2)

def get_policy_status(
    installments_paid: int, 
    paying_term: int, 
    premium_paid_date: date, 
    payment_mode: PaymentMode
) -> PolicyStatus:
    """Determine policy status based on payment history."""
    if not premium_paid_date:
        return PolicyStatus.UNKNOWN
    
    # Calculate grace period based on payment mode
    grace_days = {
        PaymentMode.MONTHLY: 30,
        PaymentMode.QUARTERLY: 90,
        PaymentMode.HALF_YEARLY: 180,
        PaymentMode.YEARLY: 365
    }
    
    days_since_payment = (datetime.now().date() - premium_paid_date).days
    grace_period = grace_days.get(payment_mode, 30)
    
    if installments_paid >= paying_term:
        return PolicyStatus.PAID_UP
    elif days_since_payment > grace_period * 2:
        return PolicyStatus.LAPSE
    elif days_since_payment > grace_period:
        return PolicyStatus.PURE_LAPSE
    else:
        return PolicyStatus.INFORCE

def format_currency(amount: float) -> str:
    """Format currency for display."""
    return f"₹{amount:,.2f}"

def create_backup_data(policies: List[Policy]) -> str:
    """Create backup data from policies list."""
    backup_data = []
    for policy in policies:
        policy_dict = policy.dict()
        # Convert datetime objects to strings for JSON serialization
        for key, value in policy_dict.items():
            if isinstance(value, (datetime, date)):
                policy_dict[key] = value.isoformat()
        backup_data.append(policy_dict)
    
    return json.dumps(backup_data, indent=2)

def parse_backup_data(backup_data: str) -> List[Dict[str, Any]]:
    """Parse backup data string to list of policy dictionaries."""
    try:
        policies_data = json.loads(backup_data)
        
        # Convert string dates back to date objects
        for policy_data in policies_data:
            for key, value in policy_data.items():
                if key in ['dob', 'doc', 'premium_paid_date', 'due_date', 'maturity_date', 'fup_date', 'date_of_loan']:
                    if value and isinstance(value, str):
                        try:
                            policy_data[key] = datetime.fromisoformat(value.replace('Z', '+00:00')).date()
                        except:
                            policy_data[key] = None
                elif key in ['created_at', 'updated_at']:
                    if value and isinstance(value, str):
                        try:
                            policy_data[key] = datetime.fromisoformat(value.replace('Z', '+00:00'))
                        except:
                            policy_data[key] = datetime.utcnow()
        
        return policies_data
    except json.JSONDecodeError:
        return []

def get_dashboard_insights(policies: List[Policy]) -> Dict[str, Any]:
    """Generate dashboard insights from policies."""
    total_policies = len(policies)
    active_policies = len([p for p in policies if p.status == PolicyStatus.INFORCE])
    
    # Calculate due renewals (next 30 days)
    today = datetime.now().date()
    due_soon = today + timedelta(days=30)
    due_renewals = len([
        p for p in policies 
        if p.due_date and today <= p.due_date <= due_soon
    ])
    
    total_premium = sum(p.premium for p in policies)
    monthly_policies = [p for p in policies if p.payment_mode == PaymentMode.MONTHLY]
    monthly_premium = sum(p.premium for p in monthly_policies)
    
    # Policy status distribution
    status_distribution = {}
    for status in PolicyStatus:
        status_distribution[status.value] = len([p for p in policies if p.status == status])
    
    # Payment mode distribution
    payment_mode_distribution = {}
    for mode in PaymentMode:
        payment_mode_distribution[mode.value] = len([p for p in policies if p.payment_mode == mode])
    
    return {
        "total_policies": total_policies,
        "active_policies": active_policies,
        "due_renewals": due_renewals,
        "total_premium": total_premium,
        "monthly_premium": monthly_premium,
        "status_distribution": status_distribution,
        "payment_mode_distribution": payment_mode_distribution,
        "lapse_rate": round((status_distribution.get("Lapse", 0) / max(total_policies, 1)) * 100, 2)
    }