from enum import Enum

class Category(str, Enum):
    ORDER_SHIPPING = "Order & Shipping"
    PAYMENTS_REFUNDS = "Payments & Refunds"
    RETURNS_EXCHANGES = "Returns & Exchanges"
    PRODUCT_ISSUE_QUALITY = "Product Issue/Quality"
    ACCOUNT_LOGIN = "Account/Login"
    WEBSITE_APP_TECHNICAL_ISSUE = "Website/App Technical Issue"
    GENERAL_INQUIRY = "General Inquiry"
    COMPLAINT_ESCALATION = "Complaint/Escalation"
    SECURITY_INCIDENT = "Security Incident"
    AMBIGUOUS_NEEDS_TRIAGE = "Ambiguous/Needs Triage"
    BILLING_FRAUD = "Billing/Fraud"
class Team(str,Enum):
    LOGISTICS_FULFILLMET = "Logistics/Fulfillment"
    BILLING_PAYMENTS = "Billing & Payments"
    PRODUCT_QUALITY_WAREHOUSE = "Product Quality/Warehouse"
    IT_ACCOUNT_SUPPORT = "IT/Account Support"
    ENGINEERING_PLATFORM_TECH = "Engineering/Platform Tech"
    TIER1_CUSTOMER_SUPPORT = "Tier-1 Customer Support"
    CUSTOMER_SUCCESS_RETENTION = "Customer Success/Retention"
    IT_SUPPORT = "IT/Support"
    TRIAGE_TEAM = "Triage Team"
    NONE = "None"
    FRAUD_TEAM = "Fraud Team"
class Priority(str,Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

class Confidence(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

CATEGORY_TEAM_MAP : dict[Category, Team] = {
    Category.ORDER_SHIPPING: Team.LOGISTICS_FULFILLMET,
    Category.PAYMENTS_REFUNDS: Team.BILLING_PAYMENTS,
    Category.RETURNS_EXCHANGES: Team.LOGISTICS_FULFILLMET,
    Category.PRODUCT_ISSUE_QUALITY: Team.PRODUCT_QUALITY_WAREHOUSE,
    Category.ACCOUNT_LOGIN: Team.IT_ACCOUNT_SUPPORT,
    Category.WEBSITE_APP_TECHNICAL_ISSUE: Team.ENGINEERING_PLATFORM_TECH,
    Category.GENERAL_INQUIRY: Team.TIER1_CUSTOMER_SUPPORT,
    Category.COMPLAINT_ESCALATION: Team.CUSTOMER_SUCCESS_RETENTION,
    Category.SECURITY_INCIDENT: Team.IT_SUPPORT,
    Category.AMBIGUOUS_NEEDS_TRIAGE: Team.TRIAGE_TEAM,
    Category.BILLING_FRAUD: Team.FRAUD_TEAM
}

def is_team_consistent(category: Category, assigned_team:Team)-> bool:
    return CATEGORY_TEAM_MAP.get(category) == assigned_team